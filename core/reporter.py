import json
from datetime import datetime
from pathlib import Path
from html import escape

from .finding import Severity
from .scanner import ScanResult


SEVERITY_ORDER = [Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW, Severity.INFO]


_BURP_SEVERITY = {
    "Critical": "High", "High": "High", "Medium": "Medium",
    "Low": "Low", "Info": "Information",
}


def to_burp(result: ScanResult, path: Path) -> None:
    """Export findings in a Burp Suite-compatible JSON issue format (importable manually)."""
    from urllib.parse import urlparse
    issues = []
    for f in _sorted(result.findings):
        u = urlparse(f.target)
        issues.append({
            "name": f.title,
            "severity": _BURP_SEVERITY[f.severity.value],
            "confidence": "Firm",
            "host": f"{u.scheme}://{u.netloc}",
            "path": u.path or "/",
            "issue_background": f.description,
            "issue_detail": f.evidence,
            "remediation_background": f.remediation,
            "vulnerability_classifications": [f.cwe] if f.cwe else [],
            "references": f.references,
        })
    payload = {
        "scanner": "webrecon",
        "target": result.target,
        "scanned_at": datetime.utcnow().isoformat() + "Z",
        "issues": issues,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def to_json(result: ScanResult, path: Path) -> None:
    payload = {
        "target": result.target,
        "scanned_at": datetime.utcnow().isoformat() + "Z",
        "duration_s": result.duration_s,
        "modules_run": result.modules_run,
        "errors": result.errors,
        "risk_score": result.risk_score,
        "summary": _summary(result),
        "findings": [{"id": f.fingerprint(), **f.to_dict()} for f in _sorted(result.findings)],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def to_html(result: ScanResult, path: Path, flavor: str = "technical") -> None:
    """flavor: 'technical' (default, all evidence), 'exec' (summary only), 'customer' (evidence redacted)."""
    summary = _summary(result)
    findings = _sorted(result.findings)

    if flavor == "exec":
        findings = [f for f in findings if f.severity in (Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM)]
        body_html = "\n".join(_finding_card(f, redact_evidence=True, hide_module=True) for f in findings)
        title_suffix = " — Executive Summary"
    elif flavor == "customer":
        body_html = "\n".join(_finding_card(f, redact_evidence=True, hide_module=False) for f in findings)
        title_suffix = " — Customer Report"
    else:
        body_html = "\n".join(_finding_card(f, redact_evidence=False, hide_module=False) for f in findings)
        title_suffix = ""

    summary_html = "".join(
        f'<span class="pill" style="background:{sev.color}">{sev.value}: {summary[sev.value]}</span>'
        for sev in SEVERITY_ORDER
    )

    owasp_breakdown = _owasp_breakdown(result)
    owasp_html = (
        "<ul>" + "".join(f"<li><strong>{escape(k)}</strong>: {v}</li>" for k, v in owasp_breakdown.items()) + "</ul>"
        if owasp_breakdown else "<p class='empty'>No OWASP-mapped findings.</p>"
    )

    html = _TEMPLATE.format(
        flavor=escape(flavor),
        target=escape(result.target),
        title_suffix=title_suffix,
        scanned_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        duration=result.duration_s,
        risk_score=result.risk_score,
        modules=", ".join(result.modules_run) or "none",
        summary_pills=summary_html,
        owasp=owasp_html,
        findings=body_html or '<p class="empty">No findings.</p>',
        errors=("<ul>" + "".join(f"<li>{escape(e)}</li>" for e in result.errors) + "</ul>") if result.errors else "<p>None</p>",
    )
    path.write_text(html, encoding="utf-8")


def _summary(result: ScanResult) -> dict[str, int]:
    counts = {s.value: 0 for s in SEVERITY_ORDER}
    for f in result.findings:
        counts[f.severity.value] += 1
    return counts


def _owasp_breakdown(result: ScanResult) -> dict[str, int]:
    out: dict[str, int] = {}
    for f in result.findings:
        if not f.owasp:
            continue
        out[f.owasp] = out.get(f.owasp, 0) + 1
    return dict(sorted(out.items()))


def _sorted(findings):
    order = {s: i for i, s in enumerate(SEVERITY_ORDER)}
    return sorted(findings, key=lambda f: order[f.severity])


def _finding_card(f, redact_evidence: bool, hide_module: bool) -> str:
    refs = ""
    if f.references:
        refs = "<p><strong>References:</strong> " + ", ".join(
            f'<a href="{escape(r)}" target="_blank" rel="noopener">{escape(r)}</a>' for r in f.references
        ) + "</p>"
    cwe = f'<p><strong>CWE:</strong> {escape(f.cwe)}</p>' if f.cwe else ""
    owasp = f'<p><strong>OWASP:</strong> {escape(f.owasp)}</p>' if f.owasp else ""
    compliance = f'<p><strong>Compliance:</strong> {escape(", ".join(f.compliance))}</p>' if f.compliance else ""
    module_label = "" if hide_module else f'<span class="module">{escape(f.module)}</span>'

    if redact_evidence:
        evidence = '<p class="redacted"><em>[evidence redacted]</em></p>'
    else:
        evidence = f'<pre>{escape(f.evidence)}</pre>' if f.evidence else ""

    return f"""
<div class="finding">
  <div class="finding-head">
    <span class="badge" style="background:{f.severity.color}">{f.severity.value}</span>
    <h3>{escape(f.title)}</h3>
    {module_label}
  </div>
  <p><strong>Target:</strong> <code>{escape(f.target)}</code></p>
  <p>{escape(f.description)}</p>
  {evidence}
  <p><strong>Remediation:</strong> {escape(f.remediation)}</p>
  {cwe}
  {owasp}
  {compliance}
  {refs}
</div>
"""


_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>webrecon — {target}{title_suffix}</title>
<style>
  body {{ font-family: -apple-system, Segoe UI, Roboto, sans-serif; max-width: 1000px; margin: 2rem auto; padding: 0 1rem; color: #222; background: #fafafa; }}
  h1 {{ margin-bottom: 0.2rem; }}
  .meta {{ color: #666; margin-bottom: 1.5rem; }}
  .flavor {{ display:inline-block; background:#222; color:#fff; padding:0.15rem 0.5rem; border-radius:4px; font-size:0.75rem; margin-left:0.5rem; }}
  .pill {{ display: inline-block; padding: 0.2rem 0.6rem; border-radius: 999px; color: white; font-size: 0.85rem; margin-right: 0.4rem; }}
  .finding {{ background: white; border-left: 4px solid #ccc; padding: 1rem 1.25rem; margin: 1rem 0; border-radius: 6px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }}
  .finding-head {{ display: flex; align-items: center; gap: 0.75rem; flex-wrap: wrap; }}
  .finding-head h3 {{ margin: 0; flex: 1; }}
  .badge {{ color: white; padding: 0.15rem 0.55rem; border-radius: 4px; font-size: 0.8rem; font-weight: 600; }}
  .module {{ color: #888; font-size: 0.85rem; font-family: monospace; }}
  pre {{ background: #f4f4f4; padding: 0.6rem; border-radius: 4px; overflow-x: auto; font-size: 0.85rem; }}
  code {{ background: #f4f4f4; padding: 0.1rem 0.35rem; border-radius: 3px; }}
  .score {{ font-size: 2rem; font-weight: 700; }}
  .empty {{ color: #888; font-style: italic; }}
  .redacted {{ color: #999; }}
  section {{ margin: 2rem 0; }}
  h2 {{ border-bottom: 1px solid #ddd; padding-bottom: 0.3rem; }}
</style>
</head>
<body>
  <h1>webrecon report <span class="flavor">{flavor}</span></h1>
  <div class="meta">
    <div><strong>Target:</strong> <code>{target}</code></div>
    <div><strong>Scanned:</strong> {scanned_at} &middot; <strong>Duration:</strong> {duration}s</div>
    <div><strong>Modules:</strong> {modules}</div>
  </div>

  <section>
    <h2>Summary</h2>
    <p class="score">Risk score: {risk_score}/10</p>
    <p>{summary_pills}</p>
  </section>

  <section>
    <h2>OWASP Top 10 breakdown</h2>
    {owasp}
  </section>

  <section>
    <h2>Findings</h2>
    {findings}
  </section>

  <section>
    <h2>Errors</h2>
    {errors}
  </section>
</body>
</html>
"""
