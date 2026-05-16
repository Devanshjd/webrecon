"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import AppShell from "@/components/app/AppShell";
import { Card, Btn } from "@/components/app/Card";
import { api } from "@/lib/api";

export default function NewTargetPage() {
  const router = useRouter();
  const [url, setUrl] = useState("");
  const [label, setLabel] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true); setErr("");
    try {
      const t = await api.createTarget({ url, label });
      router.push(`/targets/${t.id}`);
    } catch (e: any) {
      setErr(e.message); setBusy(false);
    }
  }

  return (
    <AppShell>
      <div className="mx-auto max-w-xl">
        <h1 className="text-3xl font-bold">Add a target</h1>
        <p className="mt-2 text-sm text-ink-500">After creating, you&apos;ll verify ownership before any scan can run.</p>

        <Card className="mt-8 p-6">
          {err && <div className="mb-4 rounded border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{err}</div>}
          <form onSubmit={submit} className="space-y-4">
            <div>
              <label className="text-sm text-ink-300">URL</label>
              <input
                required value={url} onChange={e => setUrl(e.target.value)}
                placeholder="https://app.example.com"
                className="mt-1 w-full rounded-lg border border-white/10 bg-ink-950 px-4 py-3 outline-none focus:border-accent"
              />
            </div>
            <div>
              <label className="text-sm text-ink-300">Label (optional)</label>
              <input
                value={label} onChange={e => setLabel(e.target.value)}
                placeholder="Production API"
                className="mt-1 w-full rounded-lg border border-white/10 bg-ink-950 px-4 py-3 outline-none focus:border-accent"
              />
            </div>
            <Btn type="submit" disabled={busy}>{busy ? "Creating…" : "Create target"}</Btn>
          </form>
        </Card>
      </div>
    </AppShell>
  );
}
