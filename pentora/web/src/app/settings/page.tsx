"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/app/AppShell";
import { Card, CardHeader } from "@/components/app/Card";
import { api, type UserMe } from "@/lib/api";

export default function SettingsPage() {
  const [me, setMe] = useState<UserMe | null>(null);
  useEffect(() => { api.me().then(setMe).catch(() => {}); }, []);
  if (!me) return <AppShell><p className="text-ink-500">Loading…</p></AppShell>;
  const org = me.orgs[0];
  return (
    <AppShell>
      <h1 className="mb-6 text-3xl font-bold">Account</h1>
      <Card className="mb-6">
        <CardHeader title="Profile" />
        <div className="space-y-3 p-6 text-sm">
          <Row k="Name"  v={me.name} />
          <Row k="Email" v={me.email} />
          <Row k="User ID" v={me.id} mono />
        </div>
      </Card>
      <Card>
        <CardHeader title="Workspace" />
        <div className="space-y-3 p-6 text-sm">
          <Row k="Name"  v={org.name} />
          <Row k="Slug"  v={org.slug} mono />
          <Row k="Plan"  v={org.plan.toUpperCase()} />
        </div>
      </Card>
    </AppShell>
  );
}

function Row({ k, v, mono }: { k: string; v: string; mono?: boolean }) {
  return (
    <div className="flex justify-between border-b border-white/5 pb-3 last:border-0 last:pb-0">
      <span className="text-ink-500">{k}</span>
      <span className={mono ? "font-mono text-ink-300" : "text-ink-100"}>{v}</span>
    </div>
  );
}
