"""Per-scan authentication: cookies, headers, or POST-login flow."""
from dataclasses import dataclass, field
from typing import Optional

import httpx


@dataclass
class AuthConfig:
    cookies: dict[str, str] = field(default_factory=dict)
    headers: dict[str, str] = field(default_factory=dict)
    login_url: Optional[str] = None
    login_data: Optional[dict] = None      # dict for form-urlencoded POST
    login_json: Optional[dict] = None      # dict for JSON POST
    login_success_marker: Optional[str] = None  # substring expected in body OR header (case-insensitive)
    bearer_token: Optional[str] = None     # convenience: sets Authorization: Bearer ...


def parse_kv_list(items: list[str]) -> dict[str, str]:
    """Parse ['Foo=bar', 'X-Token: abc'] into {'Foo':'bar','X-Token':'abc'}."""
    out: dict[str, str] = {}
    for item in items or []:
        if ":" in item and ("=" not in item or item.index(":") < item.index("=")):
            k, v = item.split(":", 1)
        elif "=" in item:
            k, v = item.split("=", 1)
        else:
            continue
        out[k.strip()] = v.strip()
    return out


async def perform_login(client: httpx.AsyncClient, cfg: AuthConfig) -> tuple[bool, str]:
    """Run the login flow and store any cookies/headers returned.
    Returns (success, message).
    """
    if not cfg.login_url:
        return True, "no login flow configured"
    try:
        if cfg.login_json is not None:
            r = await client.post(cfg.login_url, json=cfg.login_json,
                                  headers={"content-type": "application/json"})
        else:
            r = await client.post(cfg.login_url, data=cfg.login_data or {})
    except Exception as e:
        return False, f"login request failed: {e!r}"

    success = r.status_code < 400
    if cfg.login_success_marker:
        marker = cfg.login_success_marker.lower()
        body = (r.text or "").lower()
        header_blob = " ".join(f"{k}: {v}" for k, v in r.headers.items()).lower()
        success = marker in body or marker in header_blob

    # Most APIs return a token in the JSON response — try to capture it
    if success and "authorization" not in (cfg.headers or {}):
        try:
            body_json = r.json()
            for key in ("token", "access_token", "accessToken", "jwt", "id_token"):
                if isinstance(body_json, dict) and key in body_json and isinstance(body_json[key], str):
                    cfg.headers["Authorization"] = f"Bearer {body_json[key]}"
                    break
            # nested under 'authentication' or 'data'
            if "Authorization" not in cfg.headers:
                for parent in ("authentication", "data"):
                    nested = (body_json or {}).get(parent) if isinstance(body_json, dict) else None
                    if isinstance(nested, dict):
                        for key in ("token", "access_token", "jwt"):
                            if key in nested and isinstance(nested[key], str):
                                cfg.headers["Authorization"] = f"Bearer {nested[key]}"
                                break
        except Exception:
            pass

    # cookies are auto-stored on the client; merge any explicit ones
    return success, f"HTTP {r.status_code}, captured cookies: {list(r.cookies.keys()) or 'none'}"
