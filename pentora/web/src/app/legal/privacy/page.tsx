import PageShell from "@/components/PageShell";
import MarkdownPage from "@/components/MarkdownPage";

export const metadata = { title: "Privacy Policy — Pentora" };

export default function PrivacyPage() {
  return (
    <PageShell>
      <MarkdownPage title="Privacy Policy" kicker="Legal">
        <p>Last updated: May 2026.</p>
        <h2>What we collect</h2>
        <ul>
          <li>Account info: name, email (via Clerk)</li>
          <li>Billing info: payment method handled by Stripe — we never see card numbers</li>
          <li>Scan data: targets you add, scan results, audit logs</li>
        </ul>
        <h2>What we don&apos;t collect</h2>
        <ul>
          <li>Full HTTP response bodies (we summarise into &lt;200 char evidence snippets)</li>
          <li>Anything from systems you haven&apos;t verified ownership of</li>
          <li>Tracking cookies on this marketing site (no GA, no FB pixel)</li>
        </ul>
        <h2>Sharing</h2>
        <p>Never sold. Shared only with subprocessors required to run the service (Clerk, Stripe, Neon, Vercel, Railway).</p>
        <h2>Your rights</h2>
        <p>Export, correct, or delete your data anytime from Settings or by emailing <a href="mailto:privacy@pentora.io">privacy@pentora.io</a>. GDPR &amp; CCPA compliant.</p>
        <h2>Retention</h2>
        <p>Scan data retained while your account is active, deleted within 30 days of account closure.</p>
      </MarkdownPage>
    </PageShell>
  );
}
