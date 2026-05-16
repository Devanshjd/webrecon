import PageShell from "@/components/PageShell";
import MarkdownPage from "@/components/MarkdownPage";

export const metadata = { title: "Acceptable Use Policy — Pentora" };

export default function AupPage() {
  return (
    <PageShell>
      <MarkdownPage title="Acceptable Use Policy" kicker="Legal">
        <h2>The one rule</h2>
        <p><strong>You may only scan targets you own or have written permission to test.</strong></p>
        <p>Unauthorised scanning is illegal in most jurisdictions and an instant account ban here.</p>

        <h2>How we enforce this</h2>
        <ul>
          <li>Every target requires domain-ownership verification (DNS TXT or HTTP file) before any scan starts.</li>
          <li>We log every request your account makes — abuse is auditable.</li>
          <li>Repeated scans of unverified or third-party targets result in immediate termination.</li>
        </ul>

        <h2>Reporting abuse</h2>
        <p>If you believe a Pentora account is scanning your systems without authorisation, email <a href="mailto:abuse@pentora.io">abuse@pentora.io</a> with the source IPs and timestamps. We respond within 4 hours.</p>

        <h2>Other prohibited uses</h2>
        <ul>
          <li>Using Pentora to develop or stage attacks against systems</li>
          <li>Reverse-engineering the scan engine for malicious purposes</li>
          <li>Bypassing plan limits</li>
          <li>Sharing account credentials across more users than your plan allows</li>
        </ul>
      </MarkdownPage>
    </PageShell>
  );
}
