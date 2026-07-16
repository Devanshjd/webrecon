"use client";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Shield, LayoutDashboard, Target, ScanLine, Key, CreditCard, LogOut, Settings as SettingsIcon, Users, Bell, Menu, X } from "lucide-react";
import { api, clearDevUser, type UserMe } from "@/lib/api";

async function signOut(): Promise<void> {
  const w = typeof window !== "undefined" ? (window as any) : null;
  clearDevUser();
  try { await w?.Clerk?.signOut?.(); } catch {}
}

const NAV = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/targets",   label: "Targets",   icon: Target },
  { href: "/scans",     label: "Scans",     icon: ScanLine },
];

const SETTINGS_NAV = [
  { href: "/settings",               label: "Account",        icon: SettingsIcon },
  { href: "/settings/team",          label: "Team",           icon: Users },
  { href: "/settings/notifications", label: "Notifications",  icon: Bell },
  { href: "/settings/api-keys",      label: "API keys",       icon: Key },
  { href: "/settings/billing",       label: "Billing",        icon: CreditCard },
];

export default function AppShell({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  const router = useRouter();
  const [me, setMe] = useState<UserMe | null>(null);
  const [loaded, setLoaded] = useState(false);
  const [drawer, setDrawer] = useState(false);

  useEffect(() => {
    api.me()
      .then(setMe)
      .catch(() => router.push("/sign-in"))
      .finally(() => setLoaded(true));
  }, [router]);

  useEffect(() => { setDrawer(false); }, [path]);

  if (!loaded) return <div className="flex min-h-screen items-center justify-center bg-ink-950 text-ink-500">Loading…</div>;
  if (!me) return null;

  const org = me.orgs[0];

  const sidebar = (
    <>
      <Link href="/dashboard" className="flex items-center gap-2 px-6 py-5">
        <Shield className="h-5 w-5 text-accent" strokeWidth={2.4} />
        <span className="text-lg font-semibold">Pentora</span>
      </Link>
      <div className="px-3 pb-2 text-[10px] font-semibold uppercase tracking-widest text-ink-500">Workspace</div>
      <div className="mx-3 mb-4 rounded-lg border border-white/5 bg-ink-950 px-3 py-2 text-sm">
        <div className="truncate font-medium text-ink-100">{org.name}</div>
        <div className="text-xs uppercase tracking-wide text-accent">{org.plan} plan</div>
      </div>
      <nav className="flex-1 space-y-0.5 px-3">
        {NAV.map(n => {
          const active = path === n.href || path.startsWith(n.href + "/");
          return (
            <Link key={n.href} href={n.href} className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
              active ? "bg-accent/10 text-ink-100" : "text-ink-300 hover:bg-white/5 hover:text-ink-100"
            }`}>
              <n.icon className="h-4 w-4" /><span>{n.label}</span>
            </Link>
          );
        })}
        <div className="my-3 px-3 text-[10px] font-semibold uppercase tracking-widest text-ink-500">Settings</div>
        {SETTINGS_NAV.map(n => {
          const active = path === n.href;
          return (
            <Link key={n.href} href={n.href} className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
              active ? "bg-accent/10 text-ink-100" : "text-ink-300 hover:bg-white/5 hover:text-ink-100"
            }`}>
              <n.icon className="h-4 w-4" /><span>{n.label}</span>
            </Link>
          );
        })}
      </nav>
      <div className="border-t border-white/5 p-3">
        <div className="rounded-lg px-3 py-2 text-xs">
          <div className="truncate font-medium text-ink-100">{me.name || me.email}</div>
          <div className="truncate text-ink-500">{me.email}</div>
        </div>
        <button onClick={async () => { await signOut(); router.push("/"); }}
          className="mt-2 flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-ink-300 transition hover:bg-white/5 hover:text-ink-100">
          <LogOut className="h-4 w-4" /> Sign out
        </button>
      </div>
    </>
  );

  return (
    <div className="flex min-h-screen bg-ink-950">
      {/* mobile topbar */}
      <header className="fixed top-0 z-30 flex w-full items-center justify-between border-b border-white/5 bg-ink-950/80 px-4 py-3 backdrop-blur lg:hidden">
        <Link href="/dashboard" className="flex items-center gap-2">
          <Shield className="h-5 w-5 text-accent" /><span className="font-semibold">Pentora</span>
        </Link>
        <button onClick={() => setDrawer(true)} className="rounded-lg p-2 text-ink-300 hover:bg-white/5">
          <Menu className="h-5 w-5" />
        </button>
      </header>

      {/* mobile drawer */}
      {drawer && (
        <div className="fixed inset-0 z-40 lg:hidden">
          <div className="absolute inset-0 bg-black/60" onClick={() => setDrawer(false)} />
          <aside className="absolute left-0 top-0 flex h-full w-64 flex-col border-r border-white/5 bg-ink-900">
            <button onClick={() => setDrawer(false)} className="absolute right-3 top-3 rounded p-1 text-ink-500 hover:bg-white/5">
              <X className="h-5 w-5" />
            </button>
            {sidebar}
          </aside>
        </div>
      )}

      <aside className="hidden w-60 flex-shrink-0 border-r border-white/5 bg-ink-900 lg:flex lg:flex-col">
        {sidebar}
      </aside>

      <div className="flex-1 overflow-x-hidden pt-14 lg:pt-0">
        <div className="mx-auto max-w-6xl px-6 py-8">{children}</div>
      </div>
    </div>
  );
}
