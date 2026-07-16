import "./globals.css";
import type { Metadata } from "next";
import { ClerkProvider } from "@clerk/nextjs";

export const metadata: Metadata = {
  title: "Pentora — Continuous web security testing",
  description:
    "AI-powered pentest in minutes, not weeks. Find SQLi, XSS, misconfigs, and more before attackers do.",
};

const CLERK_KEY = process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const body = (
    <body className="min-h-screen bg-ink-950 font-sans text-ink-100 antialiased">{children}</body>
  );
  // Only wrap in ClerkProvider when a publishable key is configured.
  // Otherwise the app runs in dev-mode auth (X-Dev-User header).
  if (!CLERK_KEY) {
    return <html lang="en">{body}</html>;
  }
  return (
    <ClerkProvider
      publishableKey={CLERK_KEY}
      appearance={{
        variables: {
          colorPrimary: "#5eead4",
          colorBackground: "#0c0c10",
        },
      }}
    >
      <html lang="en">{body}</html>
    </ClerkProvider>
  );
}
