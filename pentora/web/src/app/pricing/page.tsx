import PageShell from "@/components/PageShell";
import Pricing from "@/components/Pricing";
import Compliance from "@/components/Compliance";

export const metadata = { title: "Pricing — Pentora" };

export default function PricingPage() {
  return (
    <PageShell>
      <section className="mx-auto max-w-3xl px-6 pb-4 pt-12 text-center">
        <p className="text-sm font-medium uppercase tracking-widest text-accent">Pricing</p>
        <h1 className="mt-3 text-5xl font-bold tracking-tight">Simple, transparent pricing.</h1>
        <p className="mt-4 text-lg text-ink-300">No "contact sales" until you need it. Cancel anytime.</p>
      </section>
      <Pricing />
      <Compliance />
    </PageShell>
  );
}
