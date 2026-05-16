"use client";
import { motion } from "framer-motion";

const BADGES = ["SOC 2", "ISO 27001", "PCI DSS", "HIPAA", "GDPR", "OWASP Top 10"];

export default function Compliance() {
  return (
    <section id="compliance" className="border-y border-white/5 bg-ink-900/30 py-16">
      <div className="mx-auto max-w-7xl px-6 text-center">
        <motion.p
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
          className="text-sm uppercase tracking-widest text-ink-500"
        >
          Findings mapped to the frameworks your auditors actually ask about
        </motion.p>
        <div className="mt-8 flex flex-wrap items-center justify-center gap-3 sm:gap-4">
          {BADGES.map((b, i) => (
            <motion.span
              key={b}
              initial={{ opacity: 0, y: 10 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.4, delay: i * 0.05 }}
              className="rounded-lg border border-white/10 bg-ink-950 px-5 py-2.5 font-mono text-sm tracking-wide text-ink-300"
            >
              {b}
            </motion.span>
          ))}
        </div>
      </div>
    </section>
  );
}
