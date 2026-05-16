# webrecon

A modular async web security scanner. Runs 11 modules (passive recon + active probing), maps every finding to OWASP Top 10 / CWE / SOC2&ISO controls, and produces JSON + HTML + Burp-importable reports. Ships with a FastAPI dashboard and a one-command Docker image.

> ⚠️ Only run against targets you own or have written authorization to test. The `--authorize` flag (or a `scope.txt` allow-list) is required for every scan.

> 📦 **[Pentora](pentora/)** — the multi-tenant SaaS product built on top of this engine: Next.js marketing site + dashboard, FastAPI backend, Clerk/Stripe-ready. See `pentora/README.md`.

## Features

### Scanning
- **Passive:** DNS / subdomain enumeration (crt.sh), tech fingerprint, robots.txt leaks, sensitive-file checks, TLS cert + cipher inspection, security-header audit, cookie flags, CORS misconfig
- **Active:** dir-busting with SPA-fallthrough detection, open-redirect probing, reflected-XSS detection (uniquely tagged probes in GET + POST bodies), SQL injection (error-based + time-based, GET + POST), TCP port scan (top 100)
- **GraphQL:** introspection detection + per-field SQL probing
- **OpenAPI / Swagger ingestion:** auto-detects spec at common paths, parses Swagger 2.0 and OpenAPI 3.x, iterates every endpoint with real param names

### Engineering
- Async + parallel module execution (10× faster than sequential)
- Global rate limiter (req/s cap)
- Per-request audit log
- Authentication support (bearer token, headers, cookies, form-login flow that auto-captures JWTs)
- Scope guard (`--authorize` or `scope.txt` allow-list with wildcards)
- 3 HTML report flavors: `technical` / `exec` / `customer` (evidence redacted)
- Retest mode — diff a baseline JSON against a new scan, see fixed vs. new findings
- Burp Suite-compatible JSON export
- FastAPI dashboard
- Dockerfile + docker-compose

## Install

```bash
pip install -r requirements.txt
# optional extras for the dashboard
pip install fastapi 'uvicorn[standard]' pyyaml
```

## CLI quickstart

```bash
# list every module
python -m webrecon list-modules

# scan a target (authorization required)
python -m webrecon scan https://example.com --authorize

# scope-file mode (recommended)
echo "*.mycompany.com" > scope.txt
python -m webrecon scan https://app.mycompany.com --scope scope.txt --all-flavors

# specific modules + custom rate limit
python -m webrecon scan https://example.com --authorize -m headers,cors,sqli-basic --rate 4

# diff today's scan against last week's
python -m webrecon retest baseline.json new.json
```

## Dashboard

```bash
python -m webrecon.web      # then open http://localhost:8088
```

Submit a target in the form, watch scans run live, view HTML / JSON / Burp / audit per scan.

## Docker

```bash
docker build -t webrecon .
docker run --rm -v "$PWD/reports:/work" webrecon scan https://example.com --authorize -o /work/report
# or with compose, dashboard mode:
docker compose --profile web up
```

## Layout

```
webrecon/
  cli.py                  # argparse CLI
  web.py                  # FastAPI dashboard
  Dockerfile
  core/
    scanner.py            # async orchestrator (parallel by default)
    crawler.py            # light same-host crawler + JS bundle harvest
    openapi.py            # Swagger 2.0 / OpenAPI 3.x ingester
    httpclient.py         # rate limiter + audit log + auth injection
    auth.py               # cookie/header/login config
    scope.py              # --authorize / scope.txt allow-list
    reporter.py           # JSON, HTML (3 flavors), Burp export
    compliance.py         # CWE → OWASP Top 10 → SOC2/ISO/PCI/HIPAA
    diff.py               # retest baseline vs. current
    finding.py            # Finding dataclass + Severity
    module.py             # base class
  modules/
    recon.py              # DNS, subdomains, robots.txt, sensitive files, tech fingerprint
    headers.py            # HSTS / CSP / XFO / XCTO / Referrer / Permissions-Policy
    cookies.py            # Secure / HttpOnly / SameSite
    tls.py                # cert expiry, weak versions, weak ciphers
    cors.py               # reflected origin, null origin, wildcard + credentials
    dirbust.py            # 80+ path wordlist with SPA-baseline comparison
    openredirect.py       # next/url/redirect/... param probing
    xss.py                # unique-token reflection on GET + POST bodies
    sqli.py               # error-based + time-based on GET + POST
    graphql.py            # introspection + per-field SQL probe
    portscan.py           # async top-100 TCP connect
```

## Authorized public test targets

- `https://demo.testfire.net` — IBM AltoroMutual bank demo (full SSL, login forms, lots of XSS)
- `http://zero.webappsecurity.com` — Micro Focus banking demo
- `http://testphp.vulnweb.com` — Acunetix PHP/MySQL classic (often slow)
- OWASP Juice Shop locally: `docker run -d -p 3000:3000 bkimminich/juice-shop`

## License

MIT
