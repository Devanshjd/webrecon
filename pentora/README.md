# Pentora

Continuous web security testing — SaaS product built on top of the [webrecon](https://github.com/Devanshjd/webrecon) scan engine.

> 🚀 **To deploy for free** → see [DEPLOY.md](DEPLOY.md). The whole stack runs on Vercel + Render + Neon + Clerk + Resend free tiers, $0 while you're getting started.

## What's in here

```
pentora/
  web/      Next.js 14 marketing site + app (TS + Tailwind + Framer Motion)
  api/      FastAPI backend (SQLAlchemy + SQLite for dev, Postgres-ready)
```

The frontend talks to the backend over HTTP. The backend dispatches scans to the webrecon engine (imported as a Python module from a sibling directory).

## Quickstart (local dev)

Prerequisite: `D:\my pross\webrecon` must exist next to this folder.

### 1. Start the API

```bash
cd api
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

The API auto-creates `pentora.db` (SQLite) on first run.

### 2. Start the web app

```bash
cd web
npm install
npm run dev   # http://localhost:3001
```

Visit `http://localhost:3001` for the marketing site, `/sign-up` to create a dev account.

## Auth

Dev mode (default): any email in the sign-up form logs you in. The frontend sends an `X-Dev-User` header that the backend trusts. **Disable in production** by setting `DEV_MODE=false` and configuring Clerk env vars.

## Billing

Stripe checkout + customer portal + webhook are all wired. To enable:
1. Create products + prices in Stripe dashboard
2. Set `STRIPE_SECRET_KEY`, `STRIPE_PRICE_STARTER`, `STRIPE_PRICE_PRO`, `STRIPE_PRICE_TEAM`, `STRIPE_WEBHOOK_SECRET` in `api/.env`
3. Forward webhooks: `stripe listen --forward-to localhost:8000/billing/webhook`

## Routes

### Marketing
`/` `/features` `/pricing` `/docs` `/about` `/security` `/contact` `/legal/terms` `/legal/privacy` `/legal/aup`

### App (auth required)
`/sign-in` `/sign-up` `/dashboard` `/targets` `/targets/new` `/targets/[id]` `/scans` `/scans/[id]` `/settings` `/settings/api-keys` `/settings/billing`

### API
`/me` · `/targets` · `/targets/{id}` · `/targets/{id}/verify` · `/scans` · `/scans/{id}` · `/api-keys` · `/billing/checkout` · `/billing/portal` · `/billing/webhook`

## Domain ownership verification

Every target must be verified before any scan runs. Two methods:
- **DNS TXT** on the apex: `pentora-verify=<token>`
- **HTTP file**: `/.well-known/pentora-verify.txt` containing the token

## Plan enforcement

| Plan    | Targets | Scans/mo | Modules |
|---------|---------|----------|---------|
| Free    | 1       | 5        | passive only (no active probes) |
| Starter | 3       | 30       | all |
| Pro     | 10      | unlimited | all + continuous + API + Slack |
| Team    | 50      | unlimited | all + SSO + Jira/Linear |

## Deploy

- **Frontend → Vercel:** push `web/` directory, set `NEXT_PUBLIC_API_URL` env var
- **Backend → Railway/Fly.io:** push `api/` directory, set DB + Clerk + Stripe env vars
- **DB → Neon Postgres:** set `DATABASE_URL=postgresql://…`

## License

MIT
