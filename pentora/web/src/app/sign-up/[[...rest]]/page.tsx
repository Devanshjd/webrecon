"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import Link from "next/link";
import { Shield } from "lucide-react";
import { setDevUser } from "@/lib/api";
import { SignUp } from "@clerk/nextjs";

const CLERK_KEY = process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY;

export default function SignUpPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");

  if (CLERK_KEY) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-ink-950 px-6 py-12">
        <div>
          <Link href="/" className="mb-8 flex items-center justify-center gap-2">
            <Shield className="h-6 w-6 text-accent" strokeWidth={2.4} />
            <span className="text-xl font-semibold">Pentora</span>
          </Link>
          <SignUp
            path="/sign-up"
            routing="path"
            signInUrl="/sign-in"
            fallbackRedirectUrl="/dashboard"
          />
        </div>
      </div>
    );
  }

  // dev fallback
  return (
    <div className="flex min-h-screen items-center justify-center bg-ink-950 px-6">
      <div className="w-full max-w-sm">
        <Link href="/" className="mb-8 flex items-center justify-center gap-2">
          <Shield className="h-6 w-6 text-accent" strokeWidth={2.4} />
          <span className="text-xl font-semibold">Pentora</span>
        </Link>
        <div className="rounded-2xl border border-white/10 bg-ink-900 p-8">
          <h1 className="text-2xl font-semibold">Create your account</h1>
          <p className="mt-1 text-sm text-ink-300">Free forever. No card required.</p>
          <form
            onSubmit={e => { e.preventDefault(); if (email) { setDevUser(email); router.push("/dashboard"); } }}
            className="mt-6 space-y-3"
          >
            <input required type="email" placeholder="you@company.com"
              value={email} onChange={e => setEmail(e.target.value)}
              className="w-full rounded-lg border border-white/10 bg-ink-950 px-4 py-3 outline-none focus:border-accent" />
            <button className="w-full rounded-lg bg-accent py-3 font-semibold text-ink-950 transition hover:bg-accent-glow">
              Create account
            </button>
          </form>
          <p className="mt-4 text-center text-xs text-ink-500">
            By signing up you agree to our <Link href="/legal/terms" className="text-accent hover:underline">Terms</Link> and <Link href="/legal/aup" className="text-accent hover:underline">AUP</Link>.
          </p>
          <p className="mt-6 text-center text-xs text-ink-500">
            Have an account? <Link href="/sign-in" className="text-accent hover:underline">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
