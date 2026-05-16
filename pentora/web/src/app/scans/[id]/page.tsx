"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import AppShell from "@/components/app/AppShell";
import { Card, CardHeader, SevBadge } from "@/components/app/Card";
import { api, type ScanDetail } from "@/lib/api";
import { StateChip, RiskChip } from "../../dashboard/page";

export default function ScanDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [s, setS] = useState<ScanDetail | null>(null);

  useEffect(() => {
    const load = () => api.getScan(Number(id)).then(setS).catch(() => {});
    load();
    const i = setInterval(() => {
      if (s?.state === "done" || s?.state === "error") return;
      load();
    }, 2500);
    return () => clearInterval(i);
  }, [id, s?.state]);

  if (!s) return <AppShell><p className="text-ink-500">Loading…</p></AppShell>;

  const sevOrder = ["Critical", "High", "Medium", "Low", "Info"];
  const findings = [...(s.findings || [])].sort(
    (a, b) => sevOrder.indexOf(a.severity) - sevOrder.indexOf(b.severity)
  );

  return (
    <AppShell>
      <div className="mb-6 flex items-start justify-between">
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
        <div className="mb-6 grid grid-cols-5 gap-3">
          {sevOrder.map(k => (
            <Card key={k} className="p-4 text-center">
              <div className="text-2xl font-bold">{s.summary?.[k] || 0}</div>
              <SevBadge sev={k} />
            </Card>
          ))}
        </div>
      )}

      <Card>
        <CardHeader title={`Findings (${findings.length})`} />
        {findings.length === 0 ? (
          <div className="p-12 text-center text-ink-500">{s.state === "done" ? "Clean scan — no findings." : "No findings yet."}</div>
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
