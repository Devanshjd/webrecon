"use client";
import { motion, AnimatePresence } from "framer-motion";
import { Menu, Shield, X } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

const LINKS = [
  { href: "/features", label: "Features" },
  { href: "/pricing", label: "Pricing" },
  { href: "/docs", label: "Docs" },
  { href: "/about", label: "About" },
];

export default function Nav() {
  const [open, setOpen] = useState(false);
  return (
    <motion.header
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5, ease: "easeOut" }}
      className="fixed top-0 z-50 w-full border-b border-white/5 bg-ink-950/70 backdrop-blur-md"
    >
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
        <Link href="/" className="flex items-center gap-2">
          <Shield className="h-5 w-5 text-accent" strokeWidth={2.4} />
          <span className="text-lg font-semibold tracking-tight">Pentora</span>
        </Link>
        <nav className="hidden items-center gap-8 text-sm text-ink-300 md:flex">
          {LINKS.map(l => (
            <Link key={l.href} href={l.href} className="transition hover:text-ink-100">{l.label}</Link>
          ))}
        </nav>
        <div className="flex items-center gap-3">
          <Link href="/sign-in" className="hidden text-sm text-ink-300 transition hover:text-ink-100 sm:inline">
            Sign in
          </Link>
          <Link
            href="/sign-up"
            className="rounded-full bg-accent px-4 py-2 text-sm font-medium text-ink-950 transition hover:bg-accent-glow"
          >
            Start free
          </Link>
          <button
            onClick={() => setOpen(o => !o)}
            className="rounded-lg p-2 text-ink-300 hover:bg-white/5 md:hidden"
            aria-label="menu"
          >
            {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden border-t border-white/5 bg-ink-950 md:hidden"
          >
            <div className="space-y-1 px-6 py-3">
              {LINKS.map(l => (
                <Link
                  key={l.href}
                  href={l.href}
                  onClick={() => setOpen(false)}
                  className="block rounded-lg px-3 py-2 text-sm text-ink-300 hover:bg-white/5 hover:text-ink-100"
                >
                  {l.label}
                </Link>
              ))}
              <Link
                href="/sign-in"
                onClick={() => setOpen(false)}
                className="block rounded-lg px-3 py-2 text-sm text-ink-300 hover:bg-white/5 hover:text-ink-100"
              >
                Sign in
              </Link>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.header>
  );
}
