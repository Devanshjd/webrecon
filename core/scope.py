import re
from pathlib import Path
from urllib.parse import urlparse


class ScopeError(Exception):
    pass


def load_scope(path: Path) -> list[re.Pattern]:
    """scope.txt: one host per line. '*.example.com' wildcard supported. '#' comments allowed."""
    if not path.exists():
        raise ScopeError(f"scope file not found: {path}")
    patterns = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        ln = ln.split("#", 1)[0].strip()
        if not ln:
            continue
        # convert '*.foo.com' to regex
        regex = re.escape(ln).replace(r"\*", r"[A-Za-z0-9-]+")
        patterns.append(re.compile(rf"^{regex}$", re.I))
    if not patterns:
        raise ScopeError(f"scope file is empty: {path}")
    return patterns


def in_scope(target_url: str, patterns: list[re.Pattern]) -> bool:
    host = urlparse(target_url).hostname or ""
    return any(p.match(host) for p in patterns)


def assert_authorized(target_url: str, scope_path: Path | None, authorize_flag: bool):
    """Enforce: either --authorize was passed (interactive ack) OR target host is in scope.txt."""
    if scope_path:
        patterns = load_scope(scope_path)
        if not in_scope(target_url, patterns):
            raise ScopeError(
                f"target host '{urlparse(target_url).hostname}' is not in scope file '{scope_path}'."
            )
        return
    if authorize_flag:
        return
    raise ScopeError(
        "no authorization provided. Pass --authorize to confirm you have permission, "
        "or --scope path/to/scope.txt with the target host listed."
    )
