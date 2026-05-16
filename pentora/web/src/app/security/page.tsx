import PageShell from "@/components/PageShell";
import MarkdownPage from "@/components/MarkdownPage";

export const metadata = { title: "Security — Pentora" };

export default function SecurityPage() {
  return (
    <PageShell>
      <MarkdownPage title="How we protect your data." kicker="Security">
        <h2>Data we store</h2>
        <p>Only what we need: account email, target URLs you add, scan results, audit logs.</p>

        <h2>Data we don&apos;t store</h2>
        <p>Response bodies are summarised into &lt;200 char evidence snippets. Full HTTP traffic is never persisted.</p>

        <h2>Encryption</h2>
        <ul>
          <li>TLS 1.3 in transit (Vercel-managed certs)</li>
          <li>AES-256 at rest (Postgres on Neon)</li>
          <li>API keys hashed (SHA-256) — we cannot recover a lost key, only revoke and reissue</li>
        </ul>

        <h2>Scope &amp; authorisation</h2>
        <p>You must verify domain ownership (DNS TXT or HTTP file) before any scan starts. Cross-tenant scans are blocked at the API layer.</p>

        <h2>Disclosure</h2>
        <p>Found an issue? Email <code>security@pentora.io</code>. We respond within 24 hours and credit you on the changelog if you opt-in.</p>

        <h2>Compliance</h2>
        <p>SOC 2 Type II audit in progress (target Q3 2026). ISO 27001 to follow. DPA available on request for Pro and Team plans.</p>
      </MarkdownPage>
    </PageShell>
  );
}
