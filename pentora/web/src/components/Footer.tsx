import { Shield } from "lucide-react";

export default function Footer() {
  return (
    <footer className="border-t border-white/5 py-12">
      <div className="mx-auto grid max-w-7xl grid-cols-2 gap-8 px-6 md:grid-cols-4">
        <div className="col-span-2">
          <div className="flex items-center gap-2">
            <Shield className="h-5 w-5 text-accent" strokeWidth={2.4} />
            <span className="text-lg font-semibold tracking-tight">Pentora</span>
          </div>
          <p className="mt-3 max-w-xs text-sm text-ink-500">
            Continuous web security testing for teams who don't have time for a six-figure pentest engagement.
          </p>
        </div>
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-ink-500">Product</p>
          <ul className="mt-3 space-y-2 text-sm text-ink-300">
            <li><a href="#features" className="hover:text-ink-100">Features</a></li>
            <li><a href="#pricing" className="hover:text-ink-100">Pricing</a></li>
            <li><a href="#" className="hover:text-ink-100">Docs</a></li>
            <li><a href="#" className="hover:text-ink-100">Changelog</a></li>
          </ul>
        </div>
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-ink-500">Company</p>
          <ul className="mt-3 space-y-2 text-sm text-ink-300">
            <li><a href="#" className="hover:text-ink-100">About</a></li>
            <li><a href="#" className="hover:text-ink-100">Blog</a></li>
            <li><a href="#" className="hover:text-ink-100">Security</a></li>
            <li><a href="#" className="hover:text-ink-100">Contact</a></li>
          </ul>
        </div>
      </div>
      <div className="mx-auto mt-10 flex max-w-7xl flex-col items-center justify-between gap-3 border-t border-white/5 px-6 pt-6 text-xs text-ink-500 sm:flex-row">
        <p>© 2026 Pentora. All rights reserved.</p>
        <div className="flex gap-5">
          <a href="#" className="hover:text-ink-300">Terms</a>
          <a href="#" className="hover:text-ink-300">Privacy</a>
          <a href="#" className="hover:text-ink-300">AUP</a>
          <a href="#" className="hover:text-ink-300">Status</a>
        </div>
      </div>
    </footer>
  );
}
