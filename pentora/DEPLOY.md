# Deploying Pentora

The whole stack runs on **free tiers**: Vercel (frontend) + Render (API) + Neon (Postgres) + Clerk (auth) + Resend (email) + Stripe test-mode (billing).

Total cost while you're getting started: **$0**.

---

## 1. Create the 5 accounts

You need the same 5 accounts a solo indie hacker signs up for:

| Service | Sign up | What we use it for |
|---|---|---|
| [Vercel](https://vercel.com/signup) | free | Host the Next.js frontend |
| [Render](https://render.com/signup) | free | Host the FastAPI backend |
| [Neon](https://neon.tech) | free | Postgres database (500 MB) |
| [Clerk](https://dashboard.clerk.com/sign-up) | free up to 10k MAU | User accounts, email + Google login |
| [Resend](https://resend.com/signup) | free 3k emails/mo | Transactional emails |
| (later) [Stripe](https://dashboard.stripe.com/register) | test mode free | Billing |

---

## 2. Neon — get a `DATABASE_URL`

1. Create a project. Any region works, but pick one near Render's Oregon (`us-west`) for lowest latency.
2. Copy the **pooled** connection string (starts with `postgresql://…-pooler…`).
3. Save it — you'll paste it into Render next.

---

## 3. Clerk — get auth keys

1. Create an application. Enable Email + Google (both free).
2. In **API Keys** copy:
   - `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` (frontend)
   - `CLERK_SECRET_KEY` (backend)
3. In **JWT Templates** (or **API Keys → Show JWT public key**) note your Issuer URL — looks like `https://your-app-42.clerk.accounts.dev`. That's `CLERK_JWT_ISSUER`.

---

## 4. Deploy the API to Render

1. Push this repo to GitHub (already done if you're reading this on GitHub).
2. On Render → **New → Blueprint** → connect your fork.
3. Render auto-detects [`pentora/render.yaml`](render.yaml) and asks you to fill the env-var placeholders:
   - `DATABASE_URL` — from Neon
   - `FRONTEND_URL` — your Vercel URL (fill after step 5, or use `https://pentora.vercel.app` for now)
   - `CLERK_JWT_ISSUER`, `CLERK_SECRET_KEY` — from Clerk
   - `RESEND_API_KEY` — from Resend (skip if you don't want email yet)
   - Stripe keys — skip until you're ready to charge
4. Click **Apply**. First build takes ~4 min. You'll get a URL like `https://pentora-api.onrender.com`.
5. Test: `curl https://pentora-api.onrender.com/healthz` → `{"ok": true, "dev_mode": false}`

> **Free-tier warning:** Render's free web services **sleep after 15 min idle**. Wake-up takes ~30 s (cold start). For prod, upgrade to Starter ($7/mo).

---

## 5. Deploy the frontend to Vercel

1. On Vercel → **Add New → Project** → import the same GitHub repo.
2. **Root Directory:** `pentora/web`
3. Framework preset: **Next.js** (auto-detected)
4. Environment variables:
   - `NEXT_PUBLIC_API_URL` = your Render URL from step 4
   - `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` = from Clerk
   - `CLERK_SECRET_KEY` = from Clerk
5. Deploy. First build ~2 min. You'll get `https://your-project.vercel.app`.
6. Go back to Render and update `FRONTEND_URL` to the Vercel URL.

---

## 6. Wire the Clerk webhook (recommended)

Clerk → **Webhooks** → **Add Endpoint**
- URL: `https://your-api.onrender.com/webhooks/clerk` *(planned — falls through to `/me` for now)*
- Events: `user.created`, `user.deleted`

---

## 7. Wire Stripe (optional, needed for paid plans)

1. Create products + prices in Stripe dashboard for Starter ($29), Pro ($99), Team ($299).
2. Copy the `price_…` IDs into Render env vars.
3. Add a webhook: URL `https://your-api.onrender.com/billing/webhook`, events `checkout.session.completed`, `customer.subscription.deleted`.
4. Copy the webhook signing secret → `STRIPE_WEBHOOK_SECRET`.

---

## 8. Verify a target you actually own

Once the site is live:
1. Sign up on your live Vercel URL
2. Add a target — a domain you own
3. Add the DNS TXT record `pentora-verify=<token>` on the apex
4. Click **Verify now**
5. Run a scan

---

## Local dev vs prod

| Env | Frontend | Backend | Database | Auth |
|---|---|---|---|---|
| **Local dev** | `npm run dev` (3001) | `uvicorn api.main:app` (8000) | SQLite (`pentora.db`) | Dev-mode X-Dev-User header |
| **Production** | Vercel | Render | Neon | Clerk |

The frontend and backend both detect at startup whether Clerk keys are present. **No Clerk key = dev mode**. This means you can copy the same code to prod without any dev-mode branches breaking.

---

## Troubleshooting

**"401 missing bearer token" on prod API** — you didn't set `CLERK_JWT_ISSUER` on Render, or Clerk isn't wrapping the frontend (missing `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`).

**"CORS blocked"** — set `FRONTEND_URL` on Render to your exact Vercel URL (no trailing slash).

**Render service returns 502** — cold start. Wait 30 s and retry. Or upgrade to $7/mo Starter to keep it warm.

**Postgres "sslmode required"** — Neon URLs need `?sslmode=require` appended.

**Scans time out on Render free tier** — free plan has 30 s HTTP timeouts. Long scans (port-scan, big dir-bust) may exceed this. Reduce module set or upgrade.
