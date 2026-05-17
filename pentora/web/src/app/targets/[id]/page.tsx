"use client";
import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import AppShell from "@/components/app/AppShell";
import { Card, CardHeader, Btn } from "@/components/app/Card";
import { api, type Target } from "@/lib/api";
import { CheckCircle2, AlertCircle, Copy } from "lucide-react";

export default function TargetDetail() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [t, setT] = useState<Target | null>(null);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const [modules, setModules] = useState("all");

  useEffect(() => { api.getTarget(Number(id)).then(setT).catch(e => setErr(String(e))); }, [id]);

  async function verify() {
    setBusy(true); setErr("");
    try { setT(await api.verifyTarget(Number(id))); }
    catch (e: any) { setErr(e.message); }
    finally { setBusy(false); }
  }

  async function scan() {
    setBusy(true); setErr("");
    try {
      const s = await api.createScan({ target_id: Number(id), modules });
      router.push(`/scans/${s.id}`);
    } catch (e: any) { setErr(e.message); setBusy(false); }
  }

  async function changeSchedule(v: string) {
    if (!t) return;
    try { setT(await api.setSchedule(t.id, v)); }
    catch (e: any) { setErr(e.message); }
  }

  if (!t) return <AppShell><p className="text-ink-500">{err || "Loading…"}</p></AppShell>;

  return (
    <AppShell>
      <div className="mb-6">
        <h1 className="text-3xl font-bold">{t.label}</h1>
        <p className="mt-1 font-mono text-sm text-ink-500">{t.url}</p>
      </div>

      {err && <div className="mb-4 rounded border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{err}</div>}

      {!t.verified ? (
        <Card className="mb-6">
          <CardHeader title="Verify ownership"
            subtitle="Prove you control this domain before any scan runs." />
          <div className="space-y-5 p-6">
            <div className="flex items-center gap-2 text-sm text-yellow-300">
              <AlertCircle className="h-4 w-4" /> Unverified
            </div>
            <div>
              <p className="text-sm text-ink-300">Pick one method:</p>
              <ol className="mt-3 list-decimal space-y-4 pl-5 text-sm text-ink-300">
                <li>
                  <strong>DNS TXT record</strong> on the apex domain:
                  <CopyBox text={`pentora-verify=${t.verification_token}`} />
                </li>
                <li>
                  <strong>HTTP file</strong> at <code className="rounded bg-ink-800 px-1.5 py-0.5 text-accent">{t.url.replace(/\/$/, "")}/.well-known/pentora-verify.txt</code> containing:
                  <CopyBox text={t.verification_token} />
                </li>
              </ol>
            </div>
            <Btn onClick={verify} disabled={busy}>{busy ? "Checking…" : "Verify now"}</Btn>
          </div>
        </Card>
      ) : (
        <Card className="mb-6">
          <CardHeader title="Run a scan"
            subtitle="Spin up a new scan against this verified target." />
          <div className="space-y-4 p-6">
            <div className="flex items-center gap-2 text-sm text-emerald-300">
              <CheckCircle2 className="h-4 w-4" /> Verified
            </div>
            <div>
              <label className="text-sm text-ink-300">Modules</label>
              <input value={modules} onChange={e => setModules(e.target.value)}
                placeholder="all"
                className="mt-1 w-full rounded-lg border border-white/10 bg-ink-950 px-4 py-3 font-mono text-sm outline-none focus:border-accent" />
              <p className="mt-1 text-xs text-ink-500">e.g. <code>all</code>, or <code>headers,cors,sqli-basic</code></p>
            </div>
            <Btn onClick={scan} disabled={busy}>{busy ? "Queueing…" : "Start scan"}</Btn>
          </div>
        </Card>
      )}

      {t.verified && (
        <Card className="mb-6">
          <CardHeader title="Schedule" subtitle="Re-scan automatically on a recurring basis (paid plans)." />
          <div className="flex flex-wrap items-center gap-3 p-6">
            {["off", "daily", "weekly"].map(s => (
              <button key={s} onClick={() => changeSchedule(s)}
                className={`rounded-full px-4 py-1.5 text-sm transition ${
                  t.schedule === s ? "bg-accent text-ink-950" : "border border-white/10 bg-white/5 text-ink-300 hover:bg-white/10"
                }`}>
                {s}
              </button>
            ))}
          </div>
        </Card>
      )}
    </AppShell>
  );
}

function CopyBox({ text }: { text: string }) {
  const [copied, setCopied] = useState(false);
  return (
    <div className="mt-2 flex items-center gap-2 rounded-lg border border-white/10 bg-ink-950 p-3 font-mono text-xs">
      <span className="flex-1 break-all text-accent">{text}</span>
      <button
        onClick={() => { navigator.clipboard.writeText(text); setCopied(true); setTimeout(() => setCopied(false), 1500); }}
        className="rounded p-1 text-ink-300 transition hover:bg-white/10"
      >
        {copied ? <span className="px-1 text-xs text-emerald-300">copied</span> : <Copy className="h-4 w-4" />}
      </button>
    </div>
  );
}
