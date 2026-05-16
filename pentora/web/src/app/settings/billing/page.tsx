"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/app/AppShell";
import { Card, CardHeader, Btn } from "@/components/app/Card";
import { api, type UserMe } from "@/lib/api";
import { Check } from "lucide-react";

const PLANS = [
  { id: "free",    name: "Free",    price: "$0",  features: ["1 target", "5 scans/mo", "Passive modules only"] },
  { id: "starter", name: "Starter", price: "$29", features: ["3 targets", "30 scans/mo", "All modules", "Weekly schedule"] },
  { id: "pro",     name: "Pro",     price: "$99", features: ["10 targets", "Unlimited scans", "Continuous", "API + Slack"] },
  { id: "team",    name: "Team",    price: "$299", features: ["50 targets", "Unlimited", "SSO", "Jira/Linear"] },
];

export default function BillingPage() {
  const [me, setMe] = useState<UserMe | null>(null);
  const [busy, setBusy] = useState("");
  const [err, setErr] = useState("");

  useEffect(() => { api.me().then(setMe).catch(() => {}); }, []);
  if (!me) return <AppShell><p className="text-ink-500">Loading…</p></AppShell>;
  const org = me.orgs[0];

  async function upgrade(plan: string) {
    setBusy(plan); setErr("");
    try {
      const { url } = await api.checkout(plan);
      window.location.href = url;
    } catch (e: any) { setErr(e.message); setBusy(""); }
  }
  async function manage() {
    setBusy("portal"); setErr("");
    try {
      const { url } = await api.portal();
      window.location.href = url;
    } catch (e: any) { setErr(e.message); setBusy(""); }
  }

  return (
    <AppShell>
      <h1 className="mb-2 text-3xl font-bold">Billing</h1>
      <p className="mb-6 text-sm text-ink-500">Current plan: <span className="font-semibold uppercase text-accent">{org.plan}</span></p>

      {err && <div className="mb-4 rounded border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{err}</div>}

      {org.plan !== "free" && (
        <Card className="mb-6">
          <CardHeader title="Subscription" subtitle="Manage payment method, invoices, and cancellations." />
          <div className="p-6">
            <Btn onClick={manage} disabled={busy === "portal"}>
              {busy === "portal" ? "Opening portal…" : "Open Stripe customer portal"}
            </Btn>
          </div>
        </Card>
      )}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
        {PLANS.map(p => {
          const current = org.plan === p.id;
          return (
            <Card key={p.id} className={`p-6 ${current ? "border-accent/50" : ""}`}>
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold">{p.name}</h3>
                {current && <span className="rounded bg-accent/15 px-2 py-0.5 text-xs text-accent">current</span>}
              </div>
              <div className="mt-3 text-3xl font-bold">{p.price}<span className="text-sm font-normal text-ink-500"> /mo</span></div>
              <ul className="my-5 space-y-2 text-sm">
                {p.features.map(f => (
                  <li key={f} className="flex items-start gap-2 text-ink-300">
                    <Check className="mt-0.5 h-4 w-4 flex-shrink-0 text-accent" />
                    {f}
                  </li>
                ))}
              </ul>
              {!current && p.id !== "free" && (
                <Btn onClick={() => upgrade(p.id)} disabled={busy === p.id} className="w-full justify-center">
                  {busy === p.id ? "Loading…" : `Upgrade to ${p.name}`}
                </Btn>
              )}
            </Card>
          );
        })}
      </div>

      <p className="mt-6 text-xs text-ink-500">
        Billing handled by Stripe. Add <code>STRIPE_SECRET_KEY</code> + price IDs in the API .env to enable checkout.
      </p>
    </AppShell>
  );
}
