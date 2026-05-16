"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import AppShell from "@/components/app/AppShell";
import { Card, CardHeader, SevBadge, Btn } from "@/components/app/Card";
import { api, type Scan, type Target } from "@/lib/api";
import { ArrowRight, AlertTriangle, ShieldCheck } from "lucide-react";

export default function Dashboard() {
  const [targets, setTargets] = useState<Target[]>([]);
  const [scans, setScans] = useState<Scan[]>([]);

  useEffect(() => {
    api.targets().then(setTargets).catch(() => {});
    api.scans().then(setScans).catch(() => {});
    const id = setInterval(() => { api.scans().then(setScans).catch(() => {}); }, 4000);
    return () => clearInterval(id);
  }, []);

  const verified = targets.filter(t => t.verified).length;
  const totalCrit = scans.reduce((s, x) => s + (x.summary?.Critical || 0), 0);
  const totalHigh = scans.reduce((s, x) => s + (x.summary?.High || 0), 0);
  const recent = scans.slice(0, 5);

  return (
    <AppShell>
      <div className="mb-8 flex items-center justify-between">
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <Link href="/targets/new"><Btn>Add target <ArrowRight className="h-4 w-4" /></Btn></Link>
      </div>

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <Stat label="Targets" value={String(targets.length)} sub={`${verified} verified`} />
        <Stat label="Scans (30d)" value={String(scans.length)} />
        <Stat label="Critical" value={String(totalCrit)} accent={totalCrit > 0} />
        <Stat label="High" value={String(totalHigh)} accent={totalHigh > 0} />
      </div>

      <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader title="Recent scans"
            action={<Link href="/scans" className="text-sm text-accent hover:underline">View all</Link>} />
          <div className="divide-y divide-white/5">
            {recent.length === 0 && (
              <div className="px-6 py-12 text-center text-sm text-ink-500">
                No scans yet. <Link href="/targets/new" className="text-accent hover:underline">Add a target</Link> to begin.
              </div>
            )}
            {recent.map(s => (
              <Link key={s.id} href={`/scans/${s.id}`} className="block px-6 py-3 transition hover:bg-white/5">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-sm font-medium text-ink-100">Scan #{s.id}</div>
                    <div className="text-xs text-ink-500">{new Date(s.started_at).toLocaleString()}</div>
                  </div>
                  <div className="flex items-center gap-3">
                    <StateChip state={s.state} />
                    <RiskChip risk={s.risk_score} />
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </Card>

        <Card>
          <CardHeader title="Posture" />
          <div className="p-6 space-y-3">
            <div className="flex items-center gap-3 text-sm">
              {totalCrit + totalHigh === 0 ? (
                <ShieldCheck className="h-5 w-5 text-emerald-400" />
              ) : (
                <AlertTriangle className="h-5 w-5 text-orange-400" />
              )}
              <span className="text-ink-100">
                {totalCrit + totalHigh === 0
                  ? "No critical or high findings."
                  : `${totalCrit + totalHigh} unresolved high-impact findings.`}
              </span>
            </div>
            <p className="text-xs text-ink-500">
              Tip: schedule weekly scans on every verified target to keep your risk score current.
            </p>
          </div>
        </Card>
      </div>
    </AppShell>
  );
}

function Stat({ label, value, sub, accent }: { label: string; value: string; sub?: string; accent?: boolean }) {
  return (
    <Card className="p-5">
      <p className="text-xs uppercase tracking-widest text-ink-500">{label}</p>
      <p className={`mt-1 text-3xl font-bold ${accent ? "text-orange-300" : "text-ink-100"}`}>{value}</p>
      {sub && <p className="text-xs text-ink-500">{sub}</p>}
    </Card>
  );
}

export function StateChip({ state }: { state: string }) {
  const cls = {
    queued:  "bg-ink-700 text-ink-300",
    running: "bg-yellow-500/20 text-yellow-300 animate-pulse",
    done:    "bg-emerald-500/20 text-emerald-300",
    error:   "bg-red-500/20 text-red-300",
  }[state] || "bg-ink-700 text-ink-300";
  return <span className={`rounded px-2 py-0.5 text-xs font-medium ${cls}`}>{state}</span>;
}

export function RiskChip({ risk }: { risk: number }) {
  const sev = risk >= 9 ? "Critical" : risk >= 7 ? "High" : risk >= 5 ? "Medium" : risk > 0 ? "Low" : "Info";
  return <SevBadge sev={sev} />;
}
