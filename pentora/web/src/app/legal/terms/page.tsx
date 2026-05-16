import PageShell from "@/components/PageShell";
import MarkdownPage from "@/components/MarkdownPage";

export const metadata = { title: "Terms of Service — Pentora" };

export default function TermsPage() {
  return (
    <PageShell>
      <MarkdownPage title="Terms of Service" kicker="Legal">
        <p>Last updated: May 2026.</p>
        <h2>1. Acceptance</h2>
        <p>By creating an account or using Pentora, you agree to these terms. If you don&apos;t agree, don&apos;t use the service.</p>
        <h2>2. Acceptable use</h2>
        <p>You may only scan targets you own or have written permission to test. See our <a href="/legal/aup">Acceptable Use Policy</a>.</p>
        <h2>3. Subscriptions &amp; billing</h2>
        <p>Paid plans are billed monthly in advance. Cancel anytime — your plan remains active through the end of the billing period.</p>
        <h2>4. Data</h2>
        <p>You retain ownership of all data you submit. We process it solely to provide the service.</p>
        <h2>5. Disclaimers</h2>
        <p>Pentora is provided as-is. No tool catches every vulnerability. We don&apos;t replace professional security review for high-risk systems.</p>
        <h2>6. Limitation of liability</h2>
        <p>To the maximum extent permitted by law, our liability is limited to the amount you paid us in the prior 12 months.</p>
        <h2>7. Termination</h2>
        <p>We may terminate accounts that violate the AUP. You may delete your account anytime from Settings.</p>
        <h2>8. Contact</h2>
        <p>Questions? <a href="mailto:legal@pentora.io">legal@pentora.io</a>.</p>
      </MarkdownPage>
    </PageShell>
  );
}
