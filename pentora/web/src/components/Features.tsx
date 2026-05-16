"use client";
import { motion } from "framer-motion";
import {
  Bug, Lock, Globe, Database, Server, Eye, Zap, Layers, ShieldAlert, Code2, Network,
} from "lucide-react";

const MODULES = [
  { icon: Eye,         name: "Recon",          desc: "DNS, subdomains, tech fingerprint, robots.txt" },
  { icon: Lock,        name: "TLS / Crypto",   desc: "Cert validity, weak ciphers, downgrade checks" },
  { icon: ShieldAlert, name: "Headers",        desc: "HSTS, CSP, XFO, XCTO, Referrer-Policy" },
  { icon: Network,     name: "CORS",           desc: "Reflected origin, null origin, * + credentials" },
  { icon: Bug,         name: "XSS",            desc: "Tagged probe reflection, GET + POST contexts" },
  { icon: Database,    name: "SQL Injection",  desc: "Error-based + time-based, MySQL/Postgres/MSSQL/SQLite" },
  { icon: Globe,       name: "Open Redirect",  desc: "Off-site redirect param fuzzing" },
  { icon: Server,      name: "Port Scan",      desc: "Async top-100 TCP, escalates exposed DBs" },
  { icon: Layers,      name: "Dir Bust",       desc: "Smart wordlist with SPA-baseline filter" },
  { icon: Code2,       name: "GraphQL",        desc: "Introspection check + per-field probing" },
  { icon: Zap,         name: "OpenAPI Aware",  desc: "Auto-ingests Swagger 2 / OpenAPI 3 specs" },
];

export default function Features() {
  return (
    <section id="features" className="relative py-24 sm:py-32">
      <div className="mx-auto max-w-7xl px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-100px" }}
          transition={{ duration: 0.6 }}
          className="mx-auto max-w-2xl text-center"
        >
          <p className="text-sm font-medium uppercase tracking-widest text-accent">Coverage</p>
          <h2 className="mt-3 text-4xl font-bold tracking-tight sm:text-5xl">
            11 modules. One scan.
          </h2>
          <p className="mt-4 text-lg text-ink-300">
            Pentora ships with the checks that find the bugs that get exploited — not just the ones that fill a checklist.
          </p>
        </motion.div>

        <div className="mt-16 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {MODULES.map((m, i) => (
            <motion.div
              key={m.name}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.4, delay: i * 0.04 }}
              whileHover={{ y: -4 }}
              className="group rounded-2xl border border-white/5 bg-ink-900/60 p-6 transition hover:border-accent/40"
            >
              <div className="mb-4 inline-flex h-10 w-10 items-center justify-center rounded-lg bg-accent/10 text-accent transition group-hover:bg-accent/20">
                <m.icon className="h-5 w-5" />
              </div>
              <h3 className="text-base font-semibold text-ink-100">{m.name}</h3>
              <p className="mt-1 text-sm text-ink-300">{m.desc}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
