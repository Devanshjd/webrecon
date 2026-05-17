"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/app/AppShell";
import { Card, CardHeader, Btn } from "@/components/app/Card";
import { api, type Member } from "@/lib/api";
import { Trash2, UserPlus } from "lucide-react";

export default function TeamPage() {
  const [members, setMembers] = useState<Member[] | null>(null);
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("member");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const load = () => api.members().then(setMembers).catch(e => setErr(String(e)));
  useEffect(() => { load(); }, []);

  async function invite(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true); setErr("");
    try { await api.invite(email, role); setEmail(""); load(); }
    catch (e: any) { setErr(e.message); }
    finally { setBusy(false); }
  }

  async function remove(uid: string) {
    if (!confirm("Remove this member?")) return;
    await api.removeMember(uid);
    load();
  }

  return (
    <AppShell>
      <h1 className="mb-2 text-3xl font-bold">Team</h1>
      <p className="mb-6 text-sm text-ink-500">Invite teammates to your workspace.</p>

      {err && <div className="mb-4 rounded border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{err}</div>}

      <Card className="mb-6">
        <CardHeader title="Invite a teammate" subtitle="They'll get access to all targets and scans in this workspace." />
        <form onSubmit={invite} className="flex flex-wrap gap-3 p-6">
          <input required type="email" placeholder="teammate@company.com"
            value={email} onChange={e => setEmail(e.target.value)}
            className="flex-1 min-w-[14rem] rounded-lg border border-white/10 bg-ink-950 px-4 py-2.5 outline-none focus:border-accent" />
          <select value={role} onChange={e => setRole(e.target.value)}
            className="rounded-lg border border-white/10 bg-ink-950 px-3 py-2.5 text-sm">
            <option value="member">Member</option>
            <option value="admin">Admin</option>
          </select>
          <Btn type="submit" disabled={busy}><UserPlus className="h-4 w-4" /> {busy ? "Inviting…" : "Send invite"}</Btn>
        </form>
      </Card>

      <Card>
        <CardHeader title="Members" subtitle={members ? `${members.length} total` : ""} />
        {!members ? <p className="p-6 text-ink-500">Loading…</p> : (
          <div className="divide-y divide-white/5">
            {members.map(m => (
              <div key={m.user_id} className="flex items-center justify-between px-6 py-3">
                <div>
                  <div className="text-sm font-medium text-ink-100">{m.name || m.email}</div>
                  <div className="text-xs text-ink-500">{m.email} · <span className="uppercase">{m.role}</span></div>
                </div>
                {m.role !== "owner" && (
                  <button onClick={() => remove(m.user_id)} className="rounded p-2 text-ink-500 transition hover:bg-red-500/10 hover:text-red-400">
                    <Trash2 className="h-4 w-4" />
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </Card>
    </AppShell>
  );
}
