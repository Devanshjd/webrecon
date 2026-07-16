import { SevBadge } from "./Card";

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
