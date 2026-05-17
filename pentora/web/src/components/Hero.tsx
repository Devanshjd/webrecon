"use client";
import { motion } from "framer-motion";
import { ArrowRight, Zap } from "lucide-react";
import Terminal from "./Terminal";

export default function Hero() {
  return (
    <section className="relative overflow-hidden pt-32 pb-24 sm:pt-40">
      {/* animated grid background */}
      <div className="absolute inset-0 bg-grid opacity-60 animate-gridShift" />
      {/* radial fade */}
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,transparent_0%,#070709_70%)]" />
      {/* glow orb */}
      <div className="absolute left-1/2 top-20 -z-0 h-[500px] w-[800px] -translate-x-1/2 rounded-full bg-accent/10 blur-[120px] animate-pulseGlow" />

      <div className="relative mx-auto max-w-7xl px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.1 }}
          className="mx-auto max-w-3xl text-center"
        >
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-4 py-1.5 text-xs text-ink-300">
            <Zap className="h-3 w-3 text-accent" />
            <span>11 modules · OWASP Top 10 mapped · SOC2 ready</span>
          </div>

          <h1 className="text-balance text-5xl font-bold leading-[1.05] tracking-tight sm:text-6xl md:text-7xl">
            <span className="text-gradient">Pentest in minutes.</span>
            <br />
            <span className="text-ink-100">Not weeks.</span>
          </h1>

          <p className="mx-auto mt-6 max-w-xl text-balance text-lg text-ink-300">
            Pentora continuously scans your web apps and APIs for the vulnerabilities
            that actually get exploited — SQLi, XSS, misconfigs, broken auth, and more.
          </p>

          <div className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <a
              href="/sign-up"
              className="group inline-flex items-center gap-2 rounded-full bg-accent px-6 py-3 text-sm font-semibold text-ink-950 transition hover:bg-accent-glow"
            >
              Start your first scan
              <ArrowRight className="h-4 w-4 transition group-hover:translate-x-0.5" />
            </a>
            <a
              href="#how"
              className="rounded-full border border-white/10 bg-white/5 px-6 py-3 text-sm font-medium text-ink-100 transition hover:bg-white/10"
            >
              See how it works
            </a>
          </div>

          <p className="mt-4 text-xs text-ink-500">
            Free tier. No credit card. First scan in under 60 seconds.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.4 }}
          className="relative mx-auto mt-20 max-w-4xl"
        >
          <div className="rounded-2xl border border-white/10 bg-ink-900/80 p-2 shadow-2xl glow">
            <Terminal />
          </div>
        </motion.div>
      </div>
    </section>
  );
}
