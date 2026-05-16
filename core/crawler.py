import asyncio
import re
from urllib.parse import urljoin, urlparse, parse_qsl

import httpx
from bs4 import BeautifulSoup

from .openapi import fetch_spec, extract_endpoints


# patterns to extract API endpoints from inline JS / HTML / JSON bodies
API_PATH_RE = re.compile(r"""['"](/(?:api|rest|graphql|v\d+|service|services)/[A-Za-z0-9_\-/.]+)['"]""")
FETCH_RE = re.compile(r"""(?:fetch|axios\.\w+|\.open)\s*\(\s*(?:['"][A-Z]+['"]\s*,\s*)?['"]([^'"]+)['"]""")

# common params we synthesize on parameter-less API endpoints so active modules have something to test
SYNTHETIC_PARAMS = ["q", "id", "search", "name", "user", "email"]


async def discover(client: httpx.AsyncClient, root: str, max_pages: int = 8) -> dict:
    """Light same-host crawl. Returns:
       - pages: list of fetched URLs
       - param_urls: list of (url, [param_names])  -- includes synthesised API probes
       - forms: list of {url, method, inputs}
       - api_endpoints: set of discovered API URLs (no params)
    """
    root_host = urlparse(root).netloc
    seen: set[str] = set()
    queue: list[str] = [root]
    pages: list[str] = []
    param_urls: list[tuple[str, list[str]]] = []
    forms: list[dict] = []
    api_endpoints: set[str] = set()

    # also fetch a few common JS bundle paths for SPAs
    js_bundles_to_fetch: list[str] = []

    while queue and len(pages) < max_pages:
        url = queue.pop(0)
        if url in seen:
            continue
        seen.add(url)
        try:
            r = await client.get(url, timeout=10)
        except Exception:
            continue
        ct = r.headers.get("content-type", "")
        if not any(t in ct for t in ("text/html", "application/javascript", "text/javascript", "application/json")):
            continue
        pages.append(str(r.url))
        body = r.text or ""

        # extract API endpoints from this body
        for m in API_PATH_RE.findall(body):
            api_endpoints.add(urljoin(str(r.url), m).split("#", 1)[0])
        for m in FETCH_RE.findall(body):
            if m.startswith("/") or m.startswith(("http://", "https://")):
                u = urljoin(str(r.url), m)
                if urlparse(u).netloc == root_host and any(seg in u for seg in ("/api/", "/rest/", "/graphql", "/service")):
                    api_endpoints.add(u.split("#", 1)[0])

        # collect query params on this URL itself
        qs = parse_qsl(urlparse(str(r.url)).query, keep_blank_values=True)
        if qs:
            param_urls.append((str(r.url), [k for k, _ in qs]))

        # only parse HTML for links/forms/scripts
        if "text/html" not in ct:
            continue
        soup = BeautifulSoup(body, "html.parser")

        for a in soup.find_all("a", href=True):
            href = urljoin(str(r.url), a["href"]).split("#", 1)[0]
            if urlparse(href).netloc != root_host:
                continue
            if href in seen:
                continue
            qs = parse_qsl(urlparse(href).query, keep_blank_values=True)
            if qs:
                param_urls.append((href, [k for k, _ in qs]))
            if len(pages) + len(queue) < max_pages:
                queue.append(href)

        for form in soup.find_all("form"):
            action = urljoin(str(r.url), form.get("action", ""))
            if urlparse(action).netloc and urlparse(action).netloc != root_host:
                continue
            method = (form.get("method") or "get").lower()
            inputs = [inp.get("name") for inp in form.find_all(["input", "textarea", "select"]) if inp.get("name")]
            if inputs:
                forms.append({"url": action, "method": method, "inputs": inputs})

        # queue same-host JS bundles (one round only — they often contain API URLs)
        for s in soup.find_all("script", src=True):
            src = urljoin(str(r.url), s["src"]).split("#", 1)[0]
            if urlparse(src).netloc == root_host and src not in seen:
                js_bundles_to_fetch.append(src)

    # fetch JS bundles (no recursion, no html parsing)
    for src in js_bundles_to_fetch[:10]:
        if src in seen:
            continue
        seen.add(src)
        try:
            r = await client.get(src, timeout=10)
        except Exception:
            continue
        body = r.text or ""
        for m in API_PATH_RE.findall(body):
            api_endpoints.add(urljoin(src, m).split("#", 1)[0])
        for m in FETCH_RE.findall(body):
            if m.startswith("/") or m.startswith(("http://", "https://")):
                u = urljoin(src, m)
                if urlparse(u).netloc == root_host and any(seg in u for seg in ("/api/", "/rest/", "/graphql", "/service")):
                    api_endpoints.add(u.split("#", 1)[0])

    # OpenAPI / Swagger spec discovery
    spec_url, spec = await fetch_spec(client, root)
    spec_endpoints: list[tuple[str, list[str], str]] = []
    post_endpoints: list[dict] = []  # {url, method, json_keys}
    if spec:
        try:
            spec_endpoints = extract_endpoints(root, spec_url, spec)
        except Exception:
            spec_endpoints = []
        for ep_url, ep_params, method in spec_endpoints:
            if method == "get":
                if ep_params:
                    param_urls.append((ep_url, ep_params))
                else:
                    param_urls.append((ep_url + ("&" if "?" in ep_url else "?") + "id=1&q=1", ["id", "q"]))
                api_endpoints.add(ep_url.split("?", 1)[0])
            elif method in ("post", "put", "patch"):
                # synthesise a JSON body with common keys (real schema parsing is Phase 5+)
                post_endpoints.append({
                    "url": ep_url.split("?", 1)[0],
                    "method": method,
                    "json_keys": ["q", "search", "name", "id", "email", "username", "password"],
                })

    # promote HTML POST forms into post_endpoints
    for f in forms:
        if f["method"] == "post" and f["inputs"]:
            post_endpoints.append({
                "url": f["url"],
                "method": "post",
                "form_keys": list(f["inputs"]),
            })

    # synthesise param_urls for API endpoints that have no query string
    for api_url in sorted(api_endpoints)[:40]:  # cap to avoid explosion
        parsed = urlparse(api_url)
        if parsed.query:
            qs = parse_qsl(parsed.query, keep_blank_values=True)
            param_urls.append((api_url, [k for k, _ in qs]))
        else:
            synth_qs = "&".join(f"{p}=1" for p in SYNTHETIC_PARAMS)
            param_urls.append((api_url + "?" + synth_qs, list(SYNTHETIC_PARAMS)))

    # dedupe
    seen_pairs = set()
    unique = []
    for u, ps in param_urls:
        key = (u, tuple(sorted(ps)))
        if key in seen_pairs:
            continue
        seen_pairs.add(key)
        unique.append((u, ps))

    return {
        "pages": pages,
        "param_urls": unique,
        "forms": forms,
        "api_endpoints": sorted(api_endpoints),
        "openapi_spec_url": spec_url,
        "openapi_endpoint_count": len(spec_endpoints),
        "post_endpoints": post_endpoints,
    }
