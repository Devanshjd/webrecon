export function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <div className={`rounded-xl border border-white/5 bg-ink-900 ${className}`}>{children}</div>;
}

export function CardHeader({ title, subtitle, action }: { title: string; subtitle?: string; action?: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between border-b border-white/5 px-6 py-4">
      <div>
        <h3 className="font-semibold text-ink-100">{title}</h3>
        {subtitle && <p className="text-sm text-ink-500">{subtitle}</p>}
      </div>
      {action}
    </div>
  );
}

export function SevBadge({ sev }: { sev: string }) {
  const color = {
    Critical: "bg-red-500/20 text-red-300 border-red-500/40",
    High:     "bg-orange-500/20 text-orange-300 border-orange-500/40",
    Medium:   "bg-yellow-500/20 text-yellow-300 border-yellow-500/40",
    Low:      "bg-blue-500/20 text-blue-300 border-blue-500/40",
    Info:     "bg-ink-700 text-ink-300 border-white/10",
  }[sev] || "bg-ink-700 text-ink-300 border-white/10";
  return <span className={`rounded border px-2 py-0.5 text-xs font-medium ${color}`}>{sev}</span>;
}

export function Btn({ children, variant = "primary", ...rest }: React.ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "ghost" | "danger" }) {
  const cls = {
    primary: "bg-accent text-ink-950 hover:bg-accent-glow",
    ghost:   "border border-white/10 bg-white/5 text-ink-100 hover:bg-white/10",
    danger:  "border border-red-500/30 bg-red-500/10 text-red-300 hover:bg-red-500/20",
  }[variant];
  return <button {...rest} className={`inline-flex items-center gap-2 rounded-full px-4 py-2 text-sm font-semibold transition disabled:opacity-40 ${cls} ${rest.className || ""}`}>{children}</button>;
}
