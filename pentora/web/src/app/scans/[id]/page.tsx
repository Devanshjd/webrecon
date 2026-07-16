"use client";
import { useEffect, useMemo, useState } from "react";
import { useParams } from "next/navigation";
import AppShell from "@/components/app/AppShell";
import { Card, CardHeader, SevBadge, Btn } from "@/components/app/Card";
import { api, type ScanDetail } from "@/lib/api";
import { StateChip, RiskChip } from "@/components/app/Chips";
import { Download, Filter } from "lucide-react";

const SEV_ORDER = ["Critical", "High", "Medium", "Low", "Info"];

export default function ScanDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [s, setS] = useState<ScanDetail | null>(null);
  const [sevFilter, setSevFilter] = useState<string[]>([]);
  const [moduleFilter, setModuleFilter] = useState("");

  useEffect(() => {
    const load = () => api.getScan(Number(id)).then(setS).catch(() => {});
    load();
    const i = setInterval(() => {
      if (s?.state === "done" || s?.state === "error") return;
      load();
    }, 2500);
    return () => clearInterval(i);
  }, [id, s?.state]);

  const modules = useMemo(() => {
    if (!s) return [];
    return Array.from(new Set(s.findings.map(f => f.module))).sort();
  }, [s]);

  const findings = useMemo(() => {
    if (!s) return [];
    let f = [...s.findings];
    if (sevFilter.length) f = f.filter(x => sevFilter.includes(x.severity));
    if (moduleFilter) f = f.filter(x => x.module === moduleFilter);
    return f.sort((a, b) => SEV_ORDER.indexOf(a.severity) - SEV_ORDER.indexOf(b.severity));
  }, [s, sevFilter, moduleFilter]);

  function toggleSev(v: string) {
    setSevFilter(s => s.includes(v) ? s.filter(x => x !== v) : [...s, v]);
  }

  function dl(fmt: string) {
    const apiBase = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    const dev = typeof window !== "undefined" ? localStorage.getItem("pentora_dev_user") || "" : "";
    // append dev header via query helper since browser <a> can't set headers
    fetch(`${apiBase}/scans/${id}/export?fmt=${fmt}`, { headers: { "X-Dev-User": dev } })
      .then(r => r.blob())
      .then(b => {
        const u = URL.createObjectURL(b);
        const a = document.createElement("a");
        a.href = u;
        a.download = `pentora-scan-${id}.${fmt === "markdown" ? "md" : fmt === "burp" ? "burp.json" : "json"}`;
        a.click();
        URL.revokeObjectURL(u);
      });
  }

  if (!s) return <AppShell><p className="text-ink-500">Loading…</p></AppShell>;

  return (
    <AppShell>
      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold">Scan #{s.id}</h1>
          <p className="mt-1 text-sm text-ink-500">
            Started {new Date(s.started_at).toLocaleString()} · modules <span className="font-mono">{s.modules}</span>
          </p>
        </div>
        <div className="flex items-center gap-3">
          <StateChip state={s.state} />
          {s.state === "done" && <RiskChip risk={s.risk_score} />}
        </div>
      </div>

      {s.state === "running" && (
        <div className="mb-6 rounded-lg border border-yellow-500/30 bg-yellow-500/5 p-4 text-sm text-yellow-200">
          Scan in progress — this page refreshes automatically.
        </div>
      )}
      {s.error && (
        <div className="mb-6 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
          <strong>Error:</strong> <span className="font-mono">{s.error}</span>
        </div>
      )}

      {s.state === "done" && (
        <>
          <div className="mb-6 grid grid-cols-5 gap-3">
            {SEV_ORDER.map(k => (
              <button
                key={k}
                onClick={() => toggleSev(k)}
                className={`rounded-xl border p-4 text-center transition ${
                  sevFilter.includes(k) ? "border-accent/60 bg-accent/10" : "border-white/5 bg-ink-900 hover:border-white/15"
                }`}
              >
                <div className="text-2xl font-bold">{s.summary?.[k] || 0}</div>
                <SevBadge sev={k} />
              </button>
            ))}
          </div>

          <div className="mb-4 flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-2 text-sm text-ink-500">
              <Filter className="h-4 w-4" /> Module
            </div>
            <select value={moduleFilter} onChange={e => setModuleFilter(e.target.value)}
              className="rounded-lg border border-white/10 bg-ink-900 px-3 py-1.5 text-sm">
              <option value="">all</option>
              {modules.map(m => <option key={m} value={m}>{m}</option>)}
            </select>
            {(sevFilter.length > 0 || moduleFilter) && (
              <button onClick={() => { setSevFilter([]); setModuleFilter(""); }} className="text-xs text-accent hover:underline">
                clear filters
              </button>
            )}
            <div className="flex-1" />
            <Btn variant="ghost" onClick={() => dl("json")}><Download className="h-4 w-4" /> JSON</Btn>
            <Btn variant="ghost" onClick={() => dl("burp")}><Download className="h-4 w-4" /> Burp</Btn>
            <Btn variant="ghost" onClick={() => dl("markdown")}><Download className="h-4 w-4" /> Markdown</Btn>
          </div>
        </>
      )}

      <Card>
        <CardHeader title={`Findings (${findings.length}${findings.length !== (s.findings?.length || 0) ? ` of ${s.findings.length}` : ""})`} />
        {findings.length === 0 ? (
          <div className="p-12 text-center text-ink-500">
            {s.state === "done" ? (s.findings.length === 0 ? "Clean scan — no findings." : "No findings match the active filters.") : "No findings yet."}
          </div>
        ) : (
          <div className="divide-y divide-white/5">
            {findings.map(f => (
              <div key={f.id} className="px-6 py-4">
                <div className="flex flex-wrap items-center gap-2">
                  <SevBadge sev={f.severity} />
                  <span className="font-mono text-xs text-ink-500">{f.module}</span>
                  {f.owasp && <span className="rounded bg-ink-700 px-1.5 py-0.5 font-mono text-xs text-ink-300">{f.owasp.split(" — ")[0]}</span>}
                  <h4 className="font-medium text-ink-100">{f.title}</h4>
                </div>
                <p className="mt-1 truncate font-mono text-xs text-ink-500">{f.target}</p>
                <p className="mt-2 text-sm text-ink-300">{f.description}</p>
                {f.evidence && (
                  <pre className="mt-2 overflow-x-auto rounded bg-ink-950 p-3 font-mono text-xs text-ink-300">{f.evidence}</pre>
                )}
                <p className="mt-2 text-sm text-ink-300"><strong>Fix:</strong> {f.remediation}</p>
                {f.compliance?.length > 0 && (
                  <p className="mt-1 text-xs text-ink-500">Compliance: {f.compliance.join(" · ")}</p>
                )}
              </div>
            ))}
          </div>
        )}
      </Card>
    </AppShell>
  );
}
