"use client";
import PageShell from "@/components/PageShell";
import { useState } from "react";

export const dynamic = "force-dynamic";

export default function ContactPage() {
  const [sent, setSent] = useState(false);
  return (
    <PageShell>
      <section className="mx-auto max-w-2xl px-6 py-16">
        <p className="text-sm font-medium uppercase tracking-widest text-accent">Contact</p>
        <h1 className="mt-3 text-4xl font-bold tracking-tight sm:text-5xl">Get in touch.</h1>
        <p className="mt-4 text-lg text-ink-300">
          Sales, partnerships, security disclosures — we usually reply within a few hours.
        </p>

        {sent ? (
          <div className="mt-10 rounded-xl border border-accent/30 bg-accent/5 p-6 text-ink-100">
            Thanks — we&apos;ll get back to you shortly.
          </div>
        ) : (
          <form
            onSubmit={e => { e.preventDefault(); setSent(true); }}
            className="mt-10 space-y-4"
          >
            <input required placeholder="Your name" className="w-full rounded-lg border border-white/10 bg-ink-900 px-4 py-3 text-ink-100 placeholder-ink-500 outline-none focus:border-accent" />
            <input required type="email" placeholder="Work email" className="w-full rounded-lg border border-white/10 bg-ink-900 px-4 py-3 text-ink-100 placeholder-ink-500 outline-none focus:border-accent" />
            <textarea required rows={5} placeholder="How can we help?" className="w-full rounded-lg border border-white/10 bg-ink-900 px-4 py-3 text-ink-100 placeholder-ink-500 outline-none focus:border-accent" />
            <button className="rounded-full bg-accent px-6 py-3 text-sm font-semibold text-ink-950 transition hover:bg-accent-glow">
              Send
            </button>
          </form>
        )}

        <p className="mt-8 text-sm text-ink-500">Or email <a href="mailto:hello@pentora.io" className="text-accent hover:underline">hello@pentora.io</a> directly.</p>
      </section>
    </PageShell>
  );
}
