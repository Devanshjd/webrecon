export default function MarkdownPage({ title, kicker, children }:
  { title: string; kicker?: string; children: React.ReactNode }) {
  return (
    <article className="mx-auto max-w-3xl px-6 py-16">
      {kicker && <p className="text-sm font-medium uppercase tracking-widest text-accent">{kicker}</p>}
      <h1 className="mt-3 text-4xl font-bold tracking-tight sm:text-5xl">{title}</h1>
      <div className="prose mt-10 max-w-none text-ink-300
        [&_h2]:mt-12 [&_h2]:text-2xl [&_h2]:font-semibold [&_h2]:text-ink-100
        [&_h3]:mt-8 [&_h3]:text-lg [&_h3]:font-semibold [&_h3]:text-ink-100
        [&_p]:mt-4 [&_p]:leading-relaxed
        [&_ul]:mt-4 [&_ul]:list-disc [&_ul]:pl-6 [&_li]:mt-2
        [&_code]:rounded [&_code]:bg-ink-800 [&_code]:px-1.5 [&_code]:py-0.5 [&_code]:text-accent [&_code]:font-mono [&_code]:text-sm
        [&_pre]:mt-4 [&_pre]:rounded-lg [&_pre]:bg-ink-900 [&_pre]:p-4 [&_pre]:font-mono [&_pre]:text-sm [&_pre]:overflow-x-auto
        [&_a]:text-accent [&_a]:underline">
        {children}
      </div>
    </article>
  );
}
