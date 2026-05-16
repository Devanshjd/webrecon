"use client";
import { motion } from "framer-motion";
import { Shield } from "lucide-react";

export default function Nav() {
  return (
    <motion.header
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5, ease: "easeOut" }}
      className="fixed top-0 z-50 w-full border-b border-white/5 bg-ink-950/70 backdrop-blur-md"
    >
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
        <a href="#" className="flex items-center gap-2">
          <Shield className="h-5 w-5 text-accent" strokeWidth={2.4} />
          <span className="text-lg font-semibold tracking-tight">Pentora</span>
        </a>
        <nav className="hidden items-center gap-8 text-sm text-ink-300 md:flex">
          <a href="#features" className="transition hover:text-ink-100">Features</a>
          <a href="#how" className="transition hover:text-ink-100">How it works</a>
          <a href="#pricing" className="transition hover:text-ink-100">Pricing</a>
          <a href="#compliance" className="transition hover:text-ink-100">Compliance</a>
        </nav>
        <div className="flex items-center gap-3">
          <a href="#" className="hidden text-sm text-ink-300 transition hover:text-ink-100 sm:inline">Sign in</a>
          <a
            href="#cta"
            className="rounded-full bg-accent px-4 py-2 text-sm font-medium text-ink-950 transition hover:bg-accent-glow"
          >
            Start free
          </a>
        </div>
      </div>
    </motion.header>
  );
}
