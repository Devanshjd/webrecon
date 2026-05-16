import re
from urllib.parse import urljoin, urlparse

import httpx


COMMON_SPEC_PATHS = [
    "/swagger.json", "/openapi.json",
    "/api-docs", "/api-docs/swagger.json", "/api-docs.json",
    "/v2/api-docs", "/v3/api-docs",
    "/swagger/v1/swagger.json", "/swagger/v2/swagger.json",
    "/api/swagger.json", "/api/openapi.json",
    "/.well-known/openapi.json",
    "/openapi.yaml", "/swagger.yaml",
]


_SWAGGER_UI_URL_RE = re.compile(r"""url\s*[:=]\s*['"]([^'"]+\.(?:json|yaml|yml))['"]""", re.I)
_SWAGGER_UI_URLS_RE = re.compile(r"""urls\s*[:=]\s*\[\s*\{\s*url\s*[:=]\s*['"]([^'"]+)['"]""", re.I)


async def fetch_spec(client: httpx.AsyncClient, root: str):
    """Try common spec paths and Swagger UI HTML. Return (spec_url, spec_dict) on first valid spec."""
    for path in COMMON_SPEC_PATHS + ["/api-docs/", "/swagger/", "/swagger-ui/", "/swagger-ui.html"]:
        url = urljoin(root.rstrip("/") + "/", path.lstrip("/"))
        try:
            r = await client.get(url, timeout=8)
        except Exception:
            continue
        if r.status_code != 200 or not r.content:
            continue

        spec = _parse(r)
        if _is_spec(spec):
            return url, spec

        # got HTML — could be Swagger UI; try to extract the spec URL it loads
        ct = r.headers.get("content-type", "").lower()
        if "html" in ct or r.text.lstrip().startswith("<"):
            for pat in (_SWAGGER_UI_URLS_RE, _SWAGGER_UI_URL_RE):
                m = pat.search(r.text)
                if not m:
                    continue
                spec_candidate = urljoin(url, m.group(1))
                try:
                    r2 = await client.get(spec_candidate, timeout=8)
                except Exception:
                    continue
                spec2 = _parse(r2)
                if _is_spec(spec2):
                    return spec_candidate, spec2
    return None, None


def _is_spec(s) -> bool:
    return isinstance(s, dict) and "paths" in s and ("openapi" in s or "swagger" in s)


def _parse(resp: httpx.Response):
    ct = resp.headers.get("content-type", "")
    text = resp.text
    if "json" in ct or text.lstrip().startswith("{"):
        try:
            return resp.json()
        except Exception:
            return None
    try:
        import yaml  # optional dep
        return yaml.safe_load(text)
    except Exception:
        return None


def _resolve_base(root: str, spec_url: str, spec: dict) -> str:
    """Determine the base URL for endpoints declared in the spec."""
    # OpenAPI 3.x
    servers = spec.get("servers") or []
    if servers:
        s_url = (servers[0] or {}).get("url", "")
        if s_url.startswith("http"):
            return s_url.rstrip("/")
        if s_url:
            return urljoin(root, s_url).rstrip("/")
    # Swagger 2.0
    if "host" in spec:
        schemes = spec.get("schemes") or [urlparse(root).scheme or "https"]
        scheme = schemes[0]
        host = spec["host"]
        base_path = (spec.get("basePath") or "").rstrip("/")
        return f"{scheme}://{host}{base_path}"
    # fallback: same origin as the spec
    p = urlparse(spec_url)
    return f"{p.scheme}://{p.netloc}"


def extract_endpoints(root: str, spec_url: str, spec: dict) -> list[tuple[str, list[str], str]]:
    """Walk paths × methods and return (concrete_url, [query_param_names], http_method).
    Path params are substituted with '1'. Only methods modules can currently exercise (GET) are kept;
    we still record POST/PUT for future use (modules can ignore them for now)."""
    base = _resolve_base(root, spec_url, spec)
    out: list[tuple[str, list[str], str]] = []

    paths = spec.get("paths", {}) or {}
    for path_template, ops in paths.items():
        if not isinstance(ops, dict):
            continue
        path_level = ops.get("parameters", []) or []
        for method, op in ops.items():
            m = method.lower()
            if m not in ("get", "post", "put", "delete", "patch"):
                continue
            if not isinstance(op, dict):
                continue
            params = list(path_level) + list(op.get("parameters", []) or [])
            query_params: list[str] = []
            path_subs: dict[str, str] = {}
            for p in params:
                if not isinstance(p, dict):
                    continue
                where = p.get("in")
                name = p.get("name")
                if not name:
                    continue
                if where == "query":
                    query_params.append(name)
                elif where == "path":
                    path_subs[name] = "1"

            concrete_path = path_template
            for k, v in path_subs.items():
                concrete_path = concrete_path.replace("{" + k + "}", v)

            url = base.rstrip("/") + "/" + concrete_path.lstrip("/")
            if query_params:
                qs = "&".join(f"{p}=1" for p in query_params)
                sep = "&" if "?" in url else "?"
                url_with_qs = url + sep + qs
                out.append((url_with_qs, query_params, m))
            else:
                out.append((url, [], m))
    return out
