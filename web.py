"""Minimal FastAPI dashboard.

Run:
    pip install fastapi uvicorn[standard]
    python -m webrecon.web

Then open http://localhost:8088
"""
import asyncio
import json
import secrets
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse

from .core.scanner import Scanner
from .core.reporter import to_json, to_html, to_burp
from .modules import ALL_MODULES


REPORTS_DIR = Path("./reports")
REPORTS_DIR.mkdir(exist_ok=True)

app = FastAPI(title="webrecon dashboard")
SCANS: dict[str, dict] = {}  # id -> {state, target, started, result_path}


INDEX_HTML = """<!doctype html>
<html><head><title>webrecon</title>
<style>
body { font-family: -apple-system, Segoe UI, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; }
h1 { margin-bottom: 0.2rem; }
form { background: #f4f4f4; padding: 1rem; border-radius: 6px; }
input, select, button { padding: 0.5rem; font-size: 1rem; margin: 0.2rem; }
input[type=text] { width: 60%; }
table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
th, td { padding: 0.5rem; text-align: left; border-bottom: 1px solid #ddd; }
.state-running { color: #c80; }
.state-done { color: #060; }
.state-error { color: #c00; }
a { color: #036; }
</style></head>
<body>
<h1>webrecon dashboard</h1>
<p>Run a scan, watch progress, view the report.</p>

<form action="/scan" method="post">
  <label>Target URL: <input type="text" name="target" placeholder="https://example.com" required></label><br>
  <label>Modules: <input type="text" name="modules" value="all"></label><br>
  <label>Rate (req/s): <input type="text" name="rate" value="8" style="width:5rem"></label>
  <label><input type="checkbox" name="authorize" value="1" checked> Authorized</label><br>
  <button type="submit">Start scan</button>
</form>

<h2>Scans</h2>
__SCANS__
</body></html>"""


def _scans_table() -> str:
    if not SCANS:
        return "<p><em>No scans yet.</em></p>"
    rows = []
    for sid, s in sorted(SCANS.items(), key=lambda kv: kv[1]["started"], reverse=True):
        cls = "state-" + s["state"]
        link = f'<a href="/scans/{sid}">view</a>' if s["state"] == "done" else "—"
        rows.append(
            f"<tr><td>{s['started']}</td><td>{s['target']}</td>"
            f"<td class='{cls}'>{s['state']}</td><td>{s.get('risk','')}</td><td>{link}</td></tr>"
        )
    return ("<table><tr><th>Started (UTC)</th><th>Target</th><th>State</th><th>Risk</th><th></th></tr>"
            + "".join(rows) + "</table>")


@app.get("/", response_class=HTMLResponse)
async def index():
    return INDEX_HTML.replace("__SCANS__", _scans_table())


@app.post("/scan")
async def start_scan(target: str = Form(...), modules: str = Form("all"),
                     rate: float = Form(8.0), authorize: str = Form(None)):
    if not authorize:
        raise HTTPException(400, "must check 'Authorized' to scan")
    if not target.startswith(("http://", "https://")):
        target = "https://" + target
    sid = secrets.token_hex(6)
    SCANS[sid] = {
        "state": "running",
        "target": target,
        "started": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
    }
    asyncio.create_task(_run(sid, target, modules, rate))
    return RedirectResponse("/", status_code=303)


async def _run(sid: str, target: str, modules_spec: str, rate: float):
    try:
        from .modules import MODULES_BY_NAME
        mods = ALL_MODULES if modules_spec == "all" else [MODULES_BY_NAME[m.strip()] for m in modules_spec.split(",")]
        scanner = Scanner(target, mods, rate_limit=rate, audit_path=REPORTS_DIR / f"{sid}.audit.log")
        result = await scanner.run()
        to_json(result, REPORTS_DIR / f"{sid}.json")
        to_html(result, REPORTS_DIR / f"{sid}.html", flavor="technical")
        to_burp(result, REPORTS_DIR / f"{sid}.burp.json")
        SCANS[sid].update({"state": "done", "risk": result.risk_score, "n_findings": len(result.findings)})
    except Exception as e:
        SCANS[sid].update({"state": "error", "error": repr(e)})


@app.get("/scans/{sid}", response_class=HTMLResponse)
async def view_scan(sid: str):
    if sid not in SCANS:
        raise HTTPException(404)
    p = REPORTS_DIR / f"{sid}.html"
    if not p.exists():
        raise HTTPException(404, "report not yet ready")
    return HTMLResponse(p.read_text(encoding="utf-8"))


@app.get("/scans/{sid}/json", response_class=JSONResponse)
async def view_scan_json(sid: str):
    p = REPORTS_DIR / f"{sid}.json"
    if not p.exists():
        raise HTTPException(404)
    return JSONResponse(json.loads(p.read_text(encoding="utf-8")))


@app.get("/scans/{sid}/burp", response_class=JSONResponse)
async def view_scan_burp(sid: str):
    p = REPORTS_DIR / f"{sid}.burp.json"
    if not p.exists():
        raise HTTPException(404)
    return JSONResponse(json.loads(p.read_text(encoding="utf-8")))


@app.get("/scans/{sid}/audit", response_class=PlainTextResponse)
async def view_scan_audit(sid: str):
    p = REPORTS_DIR / f"{sid}.audit.log"
    if not p.exists():
        raise HTTPException(404)
    return PlainTextResponse(p.read_text(encoding="utf-8"))


@app.get("/api/scans")
async def list_scans():
    return SCANS


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8088)
