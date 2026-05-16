"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import AppShell from "@/components/app/AppShell";
import { Card, Btn } from "@/components/app/Card";
import { api, type Target } from "@/lib/api";
import { CheckCircle2, AlertCircle, Trash2, ArrowRight } from "lucide-react";

export default function TargetsPage() {
  const [targets, setTargets] = useState<Target[] | null>(null);
  const [err, setErr] = useState("");

  const load = () => api.targets().then(setTargets).catch(e => setErr(String(e)));
  useEffect(() => { load(); }, []);

  async function remove(id: number) {
    if (!confirm("Delete target and all its scans?")) return;
    await api.deleteTarget(id);
    load();
  }

  return (
    <AppShell>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Targets</h1>
          <p className="text-sm text-ink-500">Verify ownership, then run scans.</p>
        </div>
        <Link href="/targets/new"><Btn>Add target</Btn></Link>
      </div>

      {err && <div className="mb-4 rounded border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{err}</div>}

      {targets === null ? <p className="text-ink-500">Loading…</p> : targets.length === 0 ? (
        <Card className="p-12 text-center">
          <p className="text-ink-300">No targets yet.</p>
          <Link href="/targets/new" className="mt-4 inline-block"><Btn>Add your first target</Btn></Link>
        </Card>
      ) : (
        <div className="space-y-2">
          {targets.map(t => (
            <Card key={t.id} className="flex items-center justify-between p-4">
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <span className="font-medium text-ink-100">{t.label}</span>
                  {t.verified ? (
                    <span className="inline-flex items-center gap-1 rounded bg-emerald-500/15 px-2 py-0.5 text-xs text-emerald-300">
                      <CheckCircle2 className="h-3 w-3" /> verified
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 rounded bg-yellow-500/15 px-2 py-0.5 text-xs text-yellow-300">
                      <AlertCircle className="h-3 w-3" /> unverified
                    </span>
                  )}
                </div>
                <div className="truncate font-mono text-xs text-ink-500">{t.url}</div>
              </div>
              <div className="flex items-center gap-2">
                <Link href={`/targets/${t.id}`}><Btn variant="ghost">Open <ArrowRight className="h-4 w-4" /></Btn></Link>
                <button onClick={() => remove(t.id)} className="rounded p-2 text-ink-500 transition hover:bg-red-500/10 hover:text-red-400">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </AppShell>
  );
}
