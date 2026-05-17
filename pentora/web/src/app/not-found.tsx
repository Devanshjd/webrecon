import Link from "next/link";
import { Shield } from "lucide-react";

export default function NotFound() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-ink-950 px-6 text-center">
      <div>
        <Shield className="mx-auto h-10 w-10 text-accent" strokeWidth={2.4} />
        <h1 className="mt-6 text-6xl font-bold tracking-tight">404</h1>
        <p className="mt-3 text-lg text-ink-300">That page doesn&apos;t exist (or never did).</p>
        <div className="mt-8 flex justify-center gap-3">
          <Link href="/" className="rounded-full bg-accent px-5 py-2.5 text-sm font-semibold text-ink-950 hover:bg-accent-glow">
            Back to home
          </Link>
          <Link href="/dashboard" className="rounded-full border border-white/10 bg-white/5 px-5 py-2.5 text-sm text-ink-100 hover:bg-white/10">
            Open dashboard
          </Link>
        </div>
      </div>
    </div>
  );
}
