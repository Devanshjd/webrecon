import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Pentora — Continuous web security testing",
  description:
    "AI-powered pentest in minutes, not weeks. Find SQLi, XSS, misconfigs, and more before attackers do.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-ink-950 font-sans text-ink-100 antialiased">{children}</body>
    </html>
  );
}
