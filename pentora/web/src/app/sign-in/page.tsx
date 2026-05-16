"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import Link from "next/link";
import { Shield } from "lucide-react";
import { setDevUser } from "@/lib/api";

export default function SignIn() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  return (
    <div className="flex min-h-screen items-center justify-center bg-ink-950 px-6">
      <div className="w-full max-w-sm">
        <Link href="/" className="mb-8 flex items-center justify-center gap-2">
          <Shield className="h-6 w-6 text-accent" strokeWidth={2.4} />
          <span className="text-xl font-semibold">Pentora</span>
        </Link>
        <div className="rounded-2xl border border-white/10 bg-ink-900 p-8">
          <h1 className="text-2xl font-semibold">Sign in</h1>
          <p className="mt-1 text-sm text-ink-300">Welcome back. Enter your email to continue.</p>
          <form
            onSubmit={e => { e.preventDefault(); if (email) { setDevUser(email); router.push("/dashboard"); } }}
            className="mt-6 space-y-3"
          >
            <input
              required type="email" placeholder="you@company.com"
              value={email} onChange={e => setEmail(e.target.value)}
              className="w-full rounded-lg border border-white/10 bg-ink-950 px-4 py-3 outline-none focus:border-accent"
            />
            <button className="w-full rounded-lg bg-accent py-3 font-semibold text-ink-950 transition hover:bg-accent-glow">
              Continue
            </button>
          </form>
          <p className="mt-6 text-center text-xs text-ink-500">
            New here? <Link href="/sign-up" className="text-accent hover:underline">Create an account</Link>
          </p>
          <p className="mt-4 rounded border border-yellow-500/30 bg-yellow-500/5 p-2 text-xs text-yellow-200">
            Dev mode: any email logs in. Add Clerk env vars to switch to real auth.
          </p>
        </div>
      </div>
    </div>
  );
}
