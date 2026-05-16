import argparse
import asyncio
import sys
from pathlib import Path
from urllib.parse import urlparse

from rich.console import Console
from rich.table import Table

import json as _json

from .core.auth import AuthConfig, parse_kv_list
from .core.scanner import Scanner
from .core.reporter import to_json, to_html, to_burp
from .core.scope import assert_authorized, ScopeError
from .core.diff import diff_reports
from .modules import ALL_MODULES, MODULES_BY_NAME


def _normalize_target(target: str) -> str:
    if not target.startswith(("http://", "https://")):
        target = "https://" + target
    parsed = urlparse(target)
    if not parsed.netloc:
        raise SystemExit(f"Invalid target: {target}")
    return target


def _pick_modules(spec: str):
    if spec == "all":
        return ALL_MODULES
    names = [n.strip() for n in spec.split(",") if n.strip()]
    picked = []
    for n in names:
        if n not in MODULES_BY_NAME:
            raise SystemExit(f"Unknown module: {n}. Available: {', '.join(MODULES_BY_NAME)}")
        picked.append(MODULES_BY_NAME[n])
    return picked


def main(argv=None):
    parser = argparse.ArgumentParser(prog="webrecon", description="Modular web security scanner.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    scan = sub.add_parser("scan", help="Run a scan against a target URL.")
    scan.add_argument("target", help="Target URL (e.g. https://example.com)")
    scan.add_argument("-m", "--modules", default="all", help="Comma-separated module names, or 'all'.")
    scan.add_argument("-o", "--output", default="report", help="Output base path (without extension).")
    scan.add_argument("--no-html", action="store_true", help="Skip HTML report.")
    scan.add_argument("--no-json", action="store_true", help="Skip JSON report.")
    scan.add_argument("--flavor", choices=["technical", "exec", "customer"], default="technical",
                      help="HTML report flavor.")
    scan.add_argument("--all-flavors", action="store_true", help="Emit all 3 HTML flavors.")
    scan.add_argument("--timeout", type=float, default=15.0)
    scan.add_argument("--rate", type=float, default=8.0, help="Max requests per second (0 to disable).")
    scan.add_argument("--audit-log", default="audit.log", help="Per-request audit log path. '-' to disable.")
    scan.add_argument("--sequential", action="store_true", help="Run modules sequentially (default: parallel).")
    scan.add_argument("--authorize", action="store_true",
                      help="Confirm you have authorization to scan the target.")
    scan.add_argument("--scope", type=Path, default=None,
                      help="Path to scope.txt allow-list. If set, target host must match.")
    scan.add_argument("--burp", action="store_true", help="Also emit a Burp-compatible JSON issue file.")
    # auth flags
    scan.add_argument("--header", action="append", default=[],
                      help='Add a request header, repeatable. e.g. --header "X-Token: abc"')
    scan.add_argument("--cookie", action="append", default=[],
                      help='Add a cookie, repeatable. e.g. --cookie "session=xyz"')
    scan.add_argument("--bearer", default=None, help="Convenience: sets Authorization: Bearer <token>.")
    scan.add_argument("--login-url", default=None, help="URL to POST credentials to.")
    scan.add_argument("--login-data", default=None,
                      help='Form data as "email=a&password=b" (form-urlencoded POST).')
    scan.add_argument("--login-json", default=None,
                      help='JSON body as a string, e.g. \'{"email":"a","password":"b"}\'.')
    scan.add_argument("--login-success", default=None,
                      help="String to look for in response body/headers to confirm login worked.")

    sub.add_parser("list-modules", help="List available modules.")

    retest = sub.add_parser("retest", help="Diff a baseline JSON report vs. a new one.")
    retest.add_argument("baseline", type=Path, help="Old report.json")
    retest.add_argument("current", type=Path, help="New report.json")

    args = parser.parse_args(argv)
    console = Console()

    if args.cmd == "list-modules":
        table = Table(title="Available modules")
        table.add_column("name", style="cyan")
        table.add_column("description")
        for mcls in ALL_MODULES:
            table.add_row(mcls.name, mcls.description)
        console.print(table)
        return 0

    if args.cmd == "retest":
        d = diff_reports(args.baseline, args.current)
        console.print(f"[bold]Diff for[/] [cyan]{d.target}[/]")
        console.print(f"  fixed:       {len(d.fixed)}")
        console.print(f"  new:         {len(d.new)}")
        console.print(f"  persistent:  {len(d.persistent)}")
        if d.new:
            console.print("\n[red bold]New findings:[/]")
            for f in d.new:
                console.print(f"  - [{f['severity']}] {f['module']}: {f['title']}")
        if d.fixed:
            console.print("\n[green bold]Fixed findings:[/]")
            for f in d.fixed:
                console.print(f"  - [{f['severity']}] {f['module']}: {f['title']}")
        return 0

    if args.cmd == "scan":
        target = _normalize_target(args.target)
        try:
            assert_authorized(target, args.scope, args.authorize)
        except ScopeError as e:
            console.print(f"[red bold]Authorization required:[/] {e}")
            return 2

        modules = _pick_modules(args.modules)
        audit_path = None if args.audit_log == "-" else Path(args.audit_log)

        auth = None
        if any([args.header, args.cookie, args.bearer, args.login_url]):
            auth = AuthConfig(
                headers=parse_kv_list(args.header),
                cookies=parse_kv_list(args.cookie),
                bearer_token=args.bearer,
                login_url=args.login_url,
                login_data=dict(p.split("=", 1) for p in (args.login_data or "").split("&") if "=" in p) or None,
                login_json=_json.loads(args.login_json) if args.login_json else None,
                login_success_marker=args.login_success,
            )

        console.print(f"[bold]webrecon[/] scanning [cyan]{target}[/]  modules={[m.name for m in modules]}  "
                      f"rate={args.rate}/s  parallel={'no' if args.sequential else 'yes'}"
                      f"{'  auth=on' if auth else ''}")
        scanner = Scanner(
            target,
            modules,
            timeout=args.timeout,
            rate_limit=args.rate,
            audit_path=audit_path,
            parallel=not args.sequential,
            auth=auth,
        )
        result = asyncio.run(scanner.run())

        table = Table(title=f"Findings — risk {result.risk_score}/10  ({result.duration_s}s)")
        table.add_column("Sev", no_wrap=True)
        table.add_column("Module", style="cyan", no_wrap=True)
        table.add_column("Title")
        table.add_column("OWASP", style="dim")
        for f in sorted(result.findings, key=lambda x: -x.severity.score):
            color = {
                "Critical": "bold red", "High": "red", "Medium": "yellow",
                "Low": "blue", "Info": "dim",
            }[f.severity.value]
            owasp_short = f.owasp.split(" — ")[0] if f.owasp else ""
            table.add_row(f"[{color}]{f.severity.value}[/]", f.module, f.title, owasp_short)
        console.print(table)

        if result.errors:
            console.print("[red]Errors:[/]")
            for e in result.errors:
                console.print(f"  - {e}")

        base = Path(args.output)
        if not args.no_json:
            jp = base.with_suffix(".json")
            to_json(result, jp)
            console.print(f"JSON report:  [green]{jp}[/]")
        if not args.no_html:
            if args.all_flavors:
                for fl in ("technical", "exec", "customer"):
                    hp = base.with_name(f"{base.name}.{fl}.html")
                    to_html(result, hp, flavor=fl)
                    console.print(f"HTML ({fl}): [green]{hp}[/]")
            else:
                hp = base.with_suffix(".html")
                to_html(result, hp, flavor=args.flavor)
                console.print(f"HTML report:  [green]{hp}[/]")
        if args.burp:
            bp = base.with_suffix(".burp.json")
            to_burp(result, bp)
            console.print(f"Burp JSON:    [green]{bp}[/]")
        if audit_path:
            console.print(f"Audit log:    [green]{audit_path}[/]")
        return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
