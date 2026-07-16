"use client";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// Grab a Clerk session token via the global that Clerk exposes when initialised.
async function getClerkToken(): Promise<string | null> {
  if (typeof window === "undefined") return null;
  const w = window as any;
  try {
    const t = await w?.Clerk?.session?.getToken?.();
    return t || null;
  } catch {
    return null;
  }
}

function getDevUser(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("pentora_dev_user");
}

export function setDevUser(email: string) {
  localStorage.setItem("pentora_dev_user", email);
}

export function clearDevUser() {
  localStorage.removeItem("pentora_dev_user");
}

async function req<T>(method: string, path: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  const token = await getClerkToken();
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  } else {
    const dev = getDevUser();
    if (dev) headers["X-Dev-User"] = dev;
  }
  const r = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!r.ok) {
    const text = await r.text();
    throw new Error(`${r.status}: ${text}`);
  }
  if (r.status === 204) return undefined as T;
  return r.json();
}

export const api = {
  me:           () => req<UserMe>("GET", "/me"),
  targets:      () => req<Target[]>("GET", "/targets"),
  createTarget: (body: { url: string; label?: string }) => req<Target>("POST", "/targets", body),
  getTarget:    (id: number) => req<Target>("GET", `/targets/${id}`),
  verifyTarget: (id: number) => req<Target>("POST", `/targets/${id}/verify`),
  deleteTarget: (id: number) => req<void>("DELETE", `/targets/${id}`),
  scans:        () => req<Scan[]>("GET", "/scans"),
  createScan:   (body: { target_id: number; modules?: string }) => req<Scan>("POST", "/scans", body),
  getScan:      (id: number) => req<ScanDetail>("GET", `/scans/${id}`),
  apiKeys:      () => req<ApiKey[]>("GET", "/api-keys"),
  createApiKey: (name: string) => req<ApiKeyCreated>("POST", `/api-keys?name=${encodeURIComponent(name)}`),
  deleteApiKey: (id: number) => req<void>("DELETE", `/api-keys/${id}`),
  checkout:     (plan: string) => req<{ url: string }>("POST", "/billing/checkout", { plan }),
  portal:       () => req<{ url: string }>("POST", "/billing/portal"),

  setSchedule:  (id: number, schedule: string) => req<Target>("PUT", `/targets/${id}/schedule?schedule=${schedule}`),

  members:      () => req<Member[]>("GET", "/org/members"),
  invite:       (email: string, role = "member") => req<Member>("POST", "/org/invite", { email, role }),
  removeMember: (uid: string) => req<void>("DELETE", `/org/members/${uid}`),
  notifs:       () => req<Notifications>("GET", "/org/notifications"),
  saveNotifs:   (body: Partial<Notifications>) => req<Notifications>("PUT", "/org/notifications", body),
};

// types
export type Org = { id: number; name: string; slug: string; plan: string };
export type UserMe = { id: string; email: string; name: string; orgs: Org[] };
export type Target = { id: number; url: string; label: string; verified: boolean; verification_token: string; schedule?: string; created_at: string };
export type Member = { user_id: string; email: string; name: string; role: string };
export type Notifications = { slack_webhook_url: string; notify_email_on_scan_done: boolean; notify_email_on_high_finding: boolean };
export type Scan = { id: number; target_id: number; state: string; risk_score: number; modules: string; started_at: string; finished_at?: string; duration_s: number; summary: Record<string, number>; error?: string };
export type Finding = { id: number; module: string; title: string; severity: string; target: string; description: string; evidence: string; remediation: string; cwe: string; owasp: string; compliance: string[]; references: string[] };
export type ScanDetail = Scan & { findings: Finding[] };
export type ApiKey = { id: number; name: string; key_prefix: string; created_at: string; last_used_at?: string };
export type ApiKeyCreated = ApiKey & { key: string };
