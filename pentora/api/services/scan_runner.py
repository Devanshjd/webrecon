"""Bridges API to the webrecon engine."""
import asyncio
import sys
from datetime import datetime
from pathlib import Path

# add the sibling webrecon path so we can import it
_WEBRECON_DIR = Path(__file__).resolve().parents[3] / "webrecon"
if str(_WEBRECON_DIR.parent) not in sys.path:
    sys.path.insert(0, str(_WEBRECON_DIR.parent))

from webrecon.core.scanner import Scanner  # noqa: E402
from webrecon.modules import ALL_MODULES, MODULES_BY_NAME  # noqa: E402

from ..db import SessionLocal
from .. import models
from .notify import notify_scan_done


async def run_scan(scan_id: int):
    db = SessionLocal()
    try:
        scan: models.Scan | None = db.get(models.Scan, scan_id)
        if not scan:
            return
        target: models.Target = scan.target
        scan.state = "running"
        db.commit()

        mods = ALL_MODULES if scan.modules == "all" else [MODULES_BY_NAME[m.strip()] for m in scan.modules.split(",") if m.strip() in MODULES_BY_NAME]

        scanner = Scanner(
            target.url,
            mods,
            timeout=15.0,
            rate_limit=8.0,
            audit_path=None,
            parallel=True,
        )
        result = await scanner.run()

        scan.state = "done"
        scan.risk_score = result.risk_score
        scan.duration_s = result.duration_s
        scan.finished_at = datetime.utcnow()
        summary = {s: 0 for s in ("Critical", "High", "Medium", "Low", "Info")}
        for f in result.findings:
            summary[f.severity.value] = summary.get(f.severity.value, 0) + 1
        scan.summary = summary

        for f in result.findings:
            db.add(models.Finding(
                scan_id=scan.id,
                module=f.module,
                title=f.title,
                severity=f.severity.value,
                target=f.target,
                description=f.description,
                evidence=f.evidence,
                remediation=f.remediation,
                cwe=f.cwe,
                owasp=f.owasp,
                compliance=f.compliance,
                references=f.references,
                fingerprint=f.fingerprint(),
            ))
        db.commit()
        try:
            await notify_scan_done(scan_id)
        except Exception:
            pass
    except Exception as e:
        scan = db.get(models.Scan, scan_id)
        if scan:
            scan.state = "error"
            scan.error = repr(e)
            scan.finished_at = datetime.utcnow()
            db.commit()
    finally:
        db.close()


def kick_off(scan_id: int):
    """Schedule a scan to run in the background (FastAPI BackgroundTasks-friendly)."""
    asyncio.create_task(run_scan(scan_id))


async def resume_orphans():
    """Called on API startup — recovers scans that were mid-flight when the process died.

    - anything 'running' is presumed dead (we can't resume a scanner) → mark 'error'
    - anything 'queued' gets re-dispatched
    """
    db = SessionLocal()
    try:
        orphans = db.query(models.Scan).filter(models.Scan.state == "running").all()
        for s in orphans:
            s.state = "error"
            s.error = "process restarted mid-scan; results discarded"
            s.finished_at = datetime.utcnow()
        db.commit()

        queued = db.query(models.Scan).filter(models.Scan.state == "queued").all()
        queued_ids = [s.id for s in queued]
    finally:
        db.close()

    for sid in queued_ids:
        asyncio.create_task(run_scan(sid))
    return {"errored": len(orphans), "requeued": len(queued_ids)}
