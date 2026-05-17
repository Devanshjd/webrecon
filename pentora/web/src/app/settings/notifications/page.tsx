"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/app/AppShell";
import { Card, CardHeader, Btn } from "@/components/app/Card";
import { api, type Notifications } from "@/lib/api";

export default function NotificationsPage() {
  const [n, setN] = useState<Notifications | null>(null);
  const [saved, setSaved] = useState(false);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => { api.notifs().then(setN).catch(e => setErr(String(e))); }, []);

  async function save(e: React.FormEvent) {
    e.preventDefault();
    if (!n) return;
    setBusy(true); setErr("");
    try { setN(await api.saveNotifs(n)); setSaved(true); setTimeout(() => setSaved(false), 2000); }
    catch (e: any) { setErr(e.message); }
    finally { setBusy(false); }
  }

  if (!n) return <AppShell><p className="text-ink-500">Loading…</p></AppShell>;

  return (
    <AppShell>
      <h1 className="mb-2 text-3xl font-bold">Notifications</h1>
      <p className="mb-6 text-sm text-ink-500">Get notified when scans finish or surface high-severity findings.</p>

      {err && <div className="mb-4 rounded border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{err}</div>}

      <Card>
        <CardHeader title="Channels" />
        <form onSubmit={save} className="space-y-6 p-6">
          <div>
            <label className="text-sm font-medium text-ink-100">Slack webhook URL</label>
            <p className="text-xs text-ink-500">Create an Incoming Webhook in Slack and paste the URL here.</p>
            <input value={n.slack_webhook_url}
              onChange={e => setN({ ...n, slack_webhook_url: e.target.value })}
              placeholder="https://hooks.slack.com/services/T.../B.../..."
              className="mt-2 w-full rounded-lg border border-white/10 bg-ink-950 px-4 py-3 font-mono text-sm outline-none focus:border-accent" />
          </div>

          <div className="space-y-3">
            <Toggle label="Email me when a scan finishes"
              checked={n.notify_email_on_scan_done}
              onChange={v => setN({ ...n, notify_email_on_scan_done: v })} />
            <Toggle label="Email me when a Critical or High finding is detected"
              checked={n.notify_email_on_high_finding}
              onChange={v => setN({ ...n, notify_email_on_high_finding: v })} />
          </div>

          <div className="flex items-center gap-3">
            <Btn type="submit" disabled={busy}>{busy ? "Saving…" : "Save"}</Btn>
            {saved && <span className="text-sm text-emerald-300">Saved.</span>}
          </div>
        </form>
      </Card>
    </AppShell>
  );
}

function Toggle({ label, checked, onChange }: { label: string; checked: boolean; onChange: (v: boolean) => void }) {
  return (
    <label className="flex cursor-pointer items-center gap-3">
      <input type="checkbox" checked={checked} onChange={e => onChange(e.target.checked)} className="sr-only peer" />
      <span className="relative h-5 w-9 rounded-full bg-ink-700 transition peer-checked:bg-accent">
        <span className={`absolute top-0.5 h-4 w-4 rounded-full bg-white transition ${checked ? "left-[18px]" : "left-0.5"}`} />
      </span>
      <span className="text-sm text-ink-100">{label}</span>
    </label>
  );
}
