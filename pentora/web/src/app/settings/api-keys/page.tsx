"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/app/AppShell";
import { Card, CardHeader, Btn } from "@/components/app/Card";
import { api, type ApiKey, type ApiKeyCreated } from "@/lib/api";
import { Trash2, Copy } from "lucide-react";

export default function ApiKeysPage() {
  const [keys, setKeys] = useState<ApiKey[] | null>(null);
  const [name, setName] = useState("");
  const [created, setCreated] = useState<ApiKeyCreated | null>(null);
  const [err, setErr] = useState("");

  const load = () => api.apiKeys().then(setKeys).catch(e => setErr(String(e)));
  useEffect(() => { load(); }, []);

  async function create(e: React.FormEvent) {
    e.preventDefault();
    if (!name) return;
    try { setCreated(await api.createApiKey(name)); setName(""); load(); }
    catch (e: any) { setErr(e.message); }
  }
  async function remove(id: number) {
    if (!confirm("Revoke this key?")) return;
    await api.deleteApiKey(id);
    load();
  }

  return (
    <AppShell>
      <h1 className="mb-2 text-3xl font-bold">API keys</h1>
      <p className="mb-6 text-sm text-ink-500">Use with the Pentora REST API. Pass as <code className="rounded bg-ink-800 px-1.5 py-0.5 text-accent">Authorization: Bearer …</code></p>

      {err && <div className="mb-4 rounded border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{err}</div>}

      {created && (
        <Card className="mb-6 border-accent/40">
          <CardHeader title="Save this key — you won't see it again" />
          <div className="space-y-3 p-6">
            <div className="flex items-center gap-2 rounded-lg border border-white/10 bg-ink-950 p-3 font-mono text-sm">
              <span className="flex-1 break-all text-accent">{created.key}</span>
              <button onClick={() => navigator.clipboard.writeText(created.key)} className="rounded p-1 hover:bg-white/10">
                <Copy className="h-4 w-4" />
              </button>
            </div>
            <Btn variant="ghost" onClick={() => setCreated(null)}>Got it</Btn>
          </div>
        </Card>
      )}

      <Card className="mb-6">
        <CardHeader title="Create a key" />
        <form onSubmit={create} className="flex gap-3 p-6">
          <input value={name} onChange={e => setName(e.target.value)}
            placeholder="e.g. CI/CD"
            className="flex-1 rounded-lg border border-white/10 bg-ink-950 px-4 py-2.5 outline-none focus:border-accent" />
          <Btn type="submit">Create</Btn>
        </form>
      </Card>

      <Card>
        <CardHeader title="Active keys" />
        {keys === null ? (
          <p className="p-6 text-ink-500">Loading…</p>
        ) : keys.length === 0 ? (
          <p className="p-6 text-ink-500">No keys yet.</p>
        ) : (
          <div className="divide-y divide-white/5">
            {keys.map(k => (
              <div key={k.id} className="flex items-center justify-between px-6 py-4">
                <div>
                  <div className="font-medium text-ink-100">{k.name}</div>
                  <div className="font-mono text-xs text-ink-500">{k.key_prefix}… · created {new Date(k.created_at).toLocaleDateString()}</div>
                </div>
                <button onClick={() => remove(k.id)} className="rounded p-2 text-ink-500 transition hover:bg-red-500/10 hover:text-red-400">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>
        )}
      </Card>
    </AppShell>
  );
}
