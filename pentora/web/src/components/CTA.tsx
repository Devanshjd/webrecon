"use client";
import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";

export default function CTA() {
  return (
    <section id="cta" className="relative overflow-hidden py-24 sm:py-32">
      <div className="absolute inset-0 bg-grid opacity-50" />
      <div className="absolute left-1/2 top-1/2 h-96 w-[700px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-accent/10 blur-[120px]" />
      <motion.div
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ duration: 0.7 }}
        className="relative mx-auto max-w-3xl px-6 text-center"
      >
        <h2 className="text-balance text-4xl font-bold tracking-tight sm:text-5xl">
          Ship secure code. Sleep through the night.
        </h2>
        <p className="mx-auto mt-5 max-w-xl text-lg text-ink-300">
          Your first scan in under 60 seconds. No credit card. Cancel anytime.
        </p>
        <div className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row">
          <a
            href="/sign-up"
            className="group inline-flex items-center gap-2 rounded-full bg-accent px-7 py-3.5 text-sm font-semibold text-ink-950 transition hover:bg-accent-glow"
          >
            Start free
            <ArrowRight className="h-4 w-4 transition group-hover:translate-x-0.5" />
          </a>
          <a
            href="/contact"
            className="rounded-full border border-white/10 bg-white/5 px-7 py-3.5 text-sm font-medium text-ink-100 transition hover:bg-white/10"
          >
            Book a demo
          </a>
        </div>
      </motion.div>
    </section>
  );
}
