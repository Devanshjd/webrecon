import PageShell from "@/components/PageShell";
import MarkdownPage from "@/components/MarkdownPage";

export const metadata = { title: "About — Pentora" };

export default function AboutPage() {
  return (
    <PageShell>
      <MarkdownPage title="Why Pentora exists." kicker="About">
        <p>Traditional pentests cost tens of thousands of dollars, take weeks to schedule, and give you a PDF that&apos;s stale the moment the report ships.</p>
        <p>Pentora runs the same checks every day, finds the bugs that get exploited in production, and tells you about them before an attacker does.</p>
        <h2>What we believe</h2>
        <ul>
          <li><strong>Security shouldn&apos;t be a luxury.</strong> Continuous testing should cost less than your team&apos;s coffee budget.</li>
          <li><strong>Findings should be actionable.</strong> Every result includes a fix, a CWE, an OWASP mapping, and a compliance tag.</li>
          <li><strong>No false positives.</strong> We&apos;d rather miss a maybe than waste your time on noise.</li>
          <li><strong>Open by default.</strong> The scan engine is open source. You can self-host if you want.</li>
        </ul>
      </MarkdownPage>
    </PageShell>
  );
}
