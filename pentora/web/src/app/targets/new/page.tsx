"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import AppShell from "@/components/app/AppShell";
import { Card, Btn } from "@/components/app/Card";
import { api } from "@/lib/api";
import { Zap } from "lucide-react";

export default function NewTargetPage() {
  const router = useRouter();
  const [url, setUrl] = useState("");
  const [label, setLabel] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  async function create(u: string, l: string) {
    setBusy(true); setErr("");
    try {
      const t = await api.createTarget({ url: u, label: l });
      // auto-verify if local — server already returns "verified" via DNS check,
      // but for localhost we hit /verify directly to fast-track demos
      if (/^(https?:\/\/)?(localhost|127\.0\.0\.1|::1)/i.test(u)) {
        try { await api.verifyTarget(t.id); } catch {}
      }
      router.push(`/targets/${t.id}`);
    } catch (e: any) { setErr(e.message); setBusy(false); }
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    await create(url, label);
  }

  async function demo() {
    await create("http://localhost:3000", "Demo (localhost:3000)");
  }

  return (
    <AppShell>
      <div className="mx-auto max-w-xl">
        <h1 className="text-3xl font-bold">Add a target</h1>
        <p className="mt-2 text-sm text-ink-500">After creating, you&apos;ll verify ownership before any scan can run.</p>

        <Card className="mt-8 p-6">
          {err && <div className="mb-4 rounded border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{err}</div>}

          <button onClick={demo} disabled={busy} type="button"
            className="mb-6 flex w-full items-center justify-between rounded-lg border border-accent/30 bg-accent/5 p-4 text-left transition hover:bg-accent/10">
            <div>
              <div className="flex items-center gap-2 font-medium text-ink-100">
                <Zap className="h-4 w-4 text-accent" /> Try a demo target
              </div>
              <p className="mt-1 text-xs text-ink-400">Adds <code className="rounded bg-ink-800 px-1 text-accent">http://localhost:3000</code> pre-verified so you can scan immediately. Spin up any local app first (or Juice Shop via Docker).</p>
            </div>
            <span className="text-sm font-semibold text-accent">Add →</span>
          </button>

          <div className="my-4 flex items-center gap-3 text-xs text-ink-500">
            <span className="h-px flex-1 bg-white/10" /> or add your own <span className="h-px flex-1 bg-white/10" />
          </div>

          <form onSubmit={submit} className="space-y-4">
            <div>
              <label className="text-sm text-ink-300">URL</label>
              <input
                required value={url} onChange={e => setUrl(e.target.value)}
                placeholder="https://app.example.com"
                className="mt-1 w-full rounded-lg border border-white/10 bg-ink-950 px-4 py-3 outline-none focus:border-accent"
              />
              <p className="mt-1 text-xs text-ink-500">Localhost and private-network targets auto-verify. Public domains require DNS or HTTP file proof.</p>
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
