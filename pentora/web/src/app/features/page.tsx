import PageShell from "@/components/PageShell";
import Features from "@/components/Features";
import HowItWorks from "@/components/HowItWorks";
import Compliance from "@/components/Compliance";

export const metadata = { title: "Features — Pentora" };

export default function FeaturesPage() {
  return (
    <PageShell>
      <section className="mx-auto max-w-3xl px-6 pb-12 pt-12 text-center">
        <p className="text-sm font-medium uppercase tracking-widest text-accent">Features</p>
        <h1 className="mt-3 text-5xl font-bold tracking-tight">Everything you need to ship safely.</h1>
        <p className="mt-4 text-lg text-ink-300">
          11 detection modules, OpenAPI-aware crawling, GraphQL introspection, Burp export, audit logs, compliance tagging — out of the box.
        </p>
      </section>
      <Features />
      <HowItWorks />
      <Compliance />
    </PageShell>
  );
}
