"use client";
import { motion } from "framer-motion";
import { Link2, Radar, FileCheck } from "lucide-react";

const STEPS = [
  {
    icon: Link2,
    title: "Connect a target",
    desc: "Paste a URL. Verify ownership with a DNS TXT record or one-line meta tag. Takes 30 seconds.",
  },
  {
    icon: Radar,
    title: "Pentora scans",
    desc: "11 modules run in parallel. We crawl your routes, ingest your OpenAPI spec, and probe for the bugs that matter.",
  },
  {
    icon: FileCheck,
    title: "Get a real report",
    desc: "Severity-scored, OWASP-mapped, SOC2-tagged. Export to Burp, Jira, or share a redacted customer copy.",
  },
];

export default function HowItWorks() {
  return (
    <section id="how" className="relative py-24 sm:py-32">
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,rgba(94,234,212,0.06)_0%,transparent_50%)]" />
      <div className="relative mx-auto max-w-7xl px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
          className="mx-auto max-w-2xl text-center"
        >
          <p className="text-sm font-medium uppercase tracking-widest text-accent">How it works</p>
          <h2 className="mt-3 text-4xl font-bold tracking-tight sm:text-5xl">
            From URL to report in three steps.
          </h2>
        </motion.div>

        <div className="mt-16 grid grid-cols-1 gap-8 md:grid-cols-3">
          {STEPS.map((s, i) => (
            <motion.div
              key={s.title}
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.5, delay: i * 0.15 }}
              className="relative"
            >
              <div className="flex items-center gap-3">
                <span className="font-mono text-3xl font-bold text-accent/40">0{i + 1}</span>
                <div className="h-px flex-1 bg-gradient-to-r from-accent/40 to-transparent" />
              </div>
              <div className="mt-6 inline-flex h-12 w-12 items-center justify-center rounded-xl bg-accent/10 text-accent">
                <s.icon className="h-6 w-6" />
              </div>
              <h3 className="mt-5 text-xl font-semibold text-ink-100">{s.title}</h3>
              <p className="mt-2 text-ink-300">{s.desc}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
