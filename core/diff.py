import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class DiffResult:
    target: str
    fixed: list[dict]      # in baseline, gone in current
    new: list[dict]        # not in baseline, present in current
    persistent: list[dict] # in both


def diff_reports(baseline_path: Path, current_path: Path) -> DiffResult:
    base = json.loads(baseline_path.read_text(encoding="utf-8"))
    cur = json.loads(current_path.read_text(encoding="utf-8"))

    base_findings = {f["id"]: f for f in base.get("findings", [])}
    cur_findings = {f["id"]: f for f in cur.get("findings", [])}

    fixed = [f for fid, f in base_findings.items() if fid not in cur_findings]
    new = [f for fid, f in cur_findings.items() if fid not in base_findings]
    persistent = [f for fid, f in cur_findings.items() if fid in base_findings]

    return DiffResult(
        target=cur.get("target", ""),
        fixed=fixed,
        new=new,
        persistent=persistent,
    )
