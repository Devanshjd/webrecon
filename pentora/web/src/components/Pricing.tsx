"use client";
import { motion } from "framer-motion";
import { Check } from "lucide-react";

const TIERS = [
  {
    name: "Free",
    price: "$0",
    period: "forever",
    desc: "Try every passive module on one target.",
    features: ["1 target", "5 scans / month", "Passive modules only", "HTML + JSON reports", "Community support"],
    cta: "Start free",
    highlight: false,
  },
  {
    name: "Starter",
    price: "$29",
    period: "/ month",
    desc: "For solo devs and small projects.",
    features: ["3 targets", "30 scans / month", "All active modules", "Weekly scheduled scans", "Email reports"],
    cta: "Start trial",
    highlight: false,
  },
  {
    name: "Pro",
    price: "$99",
    period: "/ month",
    desc: "Most teams pick this.",
    features: ["10 targets", "Unlimited scans", "Continuous monitoring", "REST API + webhooks", "Slack notifications", "Priority email support"],
    cta: "Start trial",
    highlight: true,
  },
  {
    name: "Team",
    price: "$299",
    period: "/ month",
    desc: "Multi-developer teams + integrations.",
    features: ["50 targets", "Unlimited scans", "Team seats & roles", "Jira / Linear / GitHub Issues", "SSO (Google, SAML)", "Priority support"],
    cta: "Start trial",
    highlight: false,
  },
];

export default function Pricing() {
  return (
    <section id="pricing" className="relative py-24 sm:py-32">
      <div className="mx-auto max-w-7xl px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
          className="mx-auto max-w-2xl text-center"
        >
          <p className="text-sm font-medium uppercase tracking-widest text-accent">Pricing</p>
          <h2 className="mt-3 text-4xl font-bold tracking-tight sm:text-5xl">
            Pay for coverage, not consultants.
          </h2>
          <p className="mt-4 text-lg text-ink-300">
            A traditional pentest is $5,000+ and takes weeks. Pentora runs the same checks every day for less than a coffee subscription.
          </p>
        </motion.div>

        <div className="mt-16 grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-4">
          {TIERS.map((t, i) => (
            <motion.div
              key={t.name}
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.5, delay: i * 0.08 }}
              whileHover={{ y: -6 }}
              className={`relative flex flex-col rounded-2xl border p-7 transition ${
                t.highlight
                  ? "border-accent/50 bg-accent/[0.04] glow"
                  : "border-white/5 bg-ink-900/60 hover:border-white/15"
              }`}
            >
              {t.highlight && (
                <span className="absolute -top-3 left-1/2 -translate-x-1/2 rounded-full bg-accent px-3 py-0.5 text-xs font-semibold text-ink-950">
                  Most popular
                </span>
              )}
              <div>
                <h3 className="text-lg font-semibold text-ink-100">{t.name}</h3>
                <p className="mt-1 text-sm text-ink-300">{t.desc}</p>
                <div className="mt-5 flex items-baseline gap-1">
                  <span className="text-4xl font-bold text-ink-100">{t.price}</span>
                  <span className="text-sm text-ink-500">{t.period}</span>
                </div>
              </div>
              <ul className="my-7 space-y-3 text-sm">
                {t.features.map(f => (
                  <li key={f} className="flex items-start gap-2 text-ink-300">
                    <Check className="mt-0.5 h-4 w-4 flex-shrink-0 text-accent" />
                    <span>{f}</span>
                  </li>
                ))}
              </ul>
              <a
                href="/sign-up"
                className={`mt-auto inline-flex items-center justify-center rounded-full px-4 py-2.5 text-sm font-semibold transition ${
                  t.highlight
                    ? "bg-accent text-ink-950 hover:bg-accent-glow"
                    : "border border-white/10 bg-white/5 text-ink-100 hover:bg-white/10"
                }`}
              >
                {t.cta}
              </a>
            </motion.div>
          ))}
        </div>

        <p className="mt-10 text-center text-sm text-ink-500">
          Need more? <a href="/sign-up" className="text-accent hover:underline">Talk to us about Enterprise</a> — on-prem, SLA, audit reports, dedicated success manager.
        </p>
      </div>
    </section>
  );
}
