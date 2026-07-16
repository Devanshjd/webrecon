"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import AppShell from "@/components/app/AppShell";
import { Card } from "@/components/app/Card";
import { api, type Scan } from "@/lib/api";
import { StateChip, RiskChip } from "@/components/app/Chips";

export default function ScansPage() {
  const [scans, setScans] = useState<Scan[] | null>(null);
  useEffect(() => {
    const load = () => api.scans().then(setScans).catch(() => {});
    load();
    const id = setInterval(load, 3000);
    return () => clearInterval(id);
  }, []);
  return (
    <AppShell>
      <h1 className="mb-6 text-3xl font-bold">Scans</h1>
      {scans === null ? <p className="text-ink-500">Loading…</p> : scans.length === 0 ? (
        <Card className="p-12 text-center text-ink-500">No scans yet.</Card>
      ) : (
        <Card>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-white/5 text-xs uppercase tracking-wide text-ink-500">
                <th className="px-6 py-3 text-left font-medium">#</th>
                <th className="px-6 py-3 text-left font-medium">Started</th>
                <th className="px-6 py-3 text-left font-medium">State</th>
                <th className="px-6 py-3 text-left font-medium">Risk</th>
                <th className="px-6 py-3 text-left font-medium">Findings</th>
                <th className="px-6 py-3 text-left font-medium">Duration</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {scans.map(s => (
                <tr key={s.id} className="transition hover:bg-white/5">
                  <td className="px-6 py-3">
                    <Link href={`/scans/${s.id}`} className="text-accent hover:underline">#{s.id}</Link>
                  </td>
                  <td className="px-6 py-3 text-ink-300">{new Date(s.started_at).toLocaleString()}</td>
                  <td className="px-6 py-3"><StateChip state={s.state} /></td>
                  <td className="px-6 py-3">{s.state === "done" ? <RiskChip risk={s.risk_score} /> : <span className="text-ink-500">—</span>}</td>
                  <td className="px-6 py-3 text-ink-300">
                    {Object.values(s.summary || {}).reduce((a: number, b: number) => a + b, 0) || "—"}
                  </td>
                  <td className="px-6 py-3 text-ink-500">{s.duration_s ? `${s.duration_s}s` : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </AppShell>
  );
}
