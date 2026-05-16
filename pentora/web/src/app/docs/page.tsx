import PageShell from "@/components/PageShell";
import MarkdownPage from "@/components/MarkdownPage";

export const metadata = { title: "Docs — Pentora" };

export default function DocsPage() {
  return (
    <PageShell>
      <MarkdownPage title="Documentation" kicker="Docs">
        <h2>Getting started</h2>
        <p>Create an account, add a target, verify ownership, and run your first scan in under 60 seconds.</p>

        <h3>1. Add a target</h3>
        <p>Go to <a href="/dashboard">Dashboard</a> → <strong>Targets</strong> → <strong>Add target</strong>. Paste any HTTPS URL you own.</p>

        <h3>2. Verify ownership</h3>
        <p>Pentora won&apos;t scan a target until you prove control. Two methods:</p>
        <ul>
          <li><strong>DNS TXT:</strong> add a TXT record on the apex containing <code>pentora-verify=YOUR_TOKEN</code></li>
          <li><strong>HTTP file:</strong> serve the token at <code>/.well-known/pentora-verify.txt</code></li>
        </ul>
        <p>Then click <strong>Verify now</strong>. We re-check on demand.</p>

        <h3>3. Run a scan</h3>
        <p>Click <strong>Scan</strong> on any verified target. Default runs all 11 modules in parallel; results stream in real-time.</p>

        <h2>Modules</h2>
        <ul>
          <li><code>recon</code> — DNS, subdomains, robots.txt, tech fingerprint</li>
          <li><code>tls</code> — cert validity, weak ciphers, TLS version</li>
          <li><code>headers</code> — HSTS, CSP, X-Frame, etc.</li>
          <li><code>cookies</code> — Secure / HttpOnly / SameSite</li>
          <li><code>cors</code> — reflected origin, null origin, wildcard + credentials</li>
          <li><code>dirbust</code> — wordlist with SPA-baseline filter</li>
          <li><code>open-redirect</code> — next/url/redirect param fuzzing</li>
          <li><code>xss-reflect</code> — GET + POST reflection detection</li>
          <li><code>sqli-basic</code> — error-based + time-based, GET + POST</li>
          <li><code>graphql</code> — introspection + per-field probing</li>
          <li><code>port-scan</code> — async top-100 TCP</li>
        </ul>

        <h2>API</h2>
        <p>Create an API key in <strong>Settings → API keys</strong> and pass it as a bearer token:</p>
        <pre>{`curl -H "Authorization: Bearer $PENTORA_KEY" \\
  https://api.pentora.io/scans`}</pre>

        <h2>Integrations</h2>
        <p>Slack, Jira, Linear, and GitHub Issues are available on the <a href="/pricing">Pro and Team plans</a>.</p>
      </MarkdownPage>
    </PageShell>
  );
}
