"use client";
import { motion } from "framer-motion";
import { useEffect, useState } from "react";

const LINES = [
  { text: "$ pentora scan https://yourapp.com", color: "text-ink-100" },
  { text: "→ resolving target… discovered 18 endpoints via OpenAPI", color: "text-ink-300" },
  { text: "→ running 11 modules in parallel (rate=8/s)", color: "text-ink-300" },
  { text: "✓ recon            DNS, subdomains (12), tech: Next.js + Express", color: "text-ink-300" },
  { text: "✓ tls              TLS 1.3, cert valid 287d", color: "text-emerald-300" },
  { text: "⚠ headers          Missing Content-Security-Policy        [Medium]", color: "text-yellow-300" },
  { text: "⚠ cors             ACAO reflects arbitrary origin         [High]", color: "text-orange-300" },
  { text: "✗ sqli-basic       SQL error on /api/products?id='        [Critical]", color: "text-red-400" },
  { text: "✗ xss-reflect      Reflected XSS in /search?q=…           [High]", color: "text-orange-300" },
  { text: "", color: "" },
  { text: "Risk score: 9.5/10  •  17 findings  •  2.4s", color: "text-accent font-bold" },
  { text: "Report: report.html · report.json · burp.json", color: "text-ink-500" },
];

export default function Terminal() {
  const [visible, setVisible] = useState(0);

  useEffect(() => {
    if (visible >= LINES.length) {
      const t = setTimeout(() => setVisible(0), 4000);
      return () => clearTimeout(t);
    }
    const t = setTimeout(() => setVisible(v => v + 1), visible === 0 ? 600 : 280);
    return () => clearTimeout(t);
  }, [visible]);

  return (
    <div className="overflow-hidden rounded-xl bg-ink-950 font-mono text-[13px] leading-relaxed">
      {/* window chrome */}
      <div className="flex items-center gap-1.5 border-b border-white/5 px-4 py-2.5">
        <span className="h-3 w-3 rounded-full bg-red-500/70" />
        <span className="h-3 w-3 rounded-full bg-yellow-500/70" />
        <span className="h-3 w-3 rounded-full bg-emerald-500/70" />
        <span className="ml-3 text-xs text-ink-500">pentora — scan</span>
      </div>

      <div className="h-[340px] overflow-hidden px-5 py-4">
        {LINES.slice(0, visible).map((line, i) => (
          <motion.div
            key={`${visible}-${i}`}
            initial={{ opacity: 0, x: -8 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.25 }}
            className={`${line.color} whitespace-pre`}
          >
            {line.text || " "}
          </motion.div>
        ))}
        {visible < LINES.length && (
          <span className="inline-block h-4 w-2 animate-pulse bg-accent align-middle" />
        )}
      </div>
    </div>
  );
}
