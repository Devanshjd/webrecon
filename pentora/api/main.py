import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import init_db
from .routers import me, targets, scans, apikeys, billing, org
from .services.scheduler import loop as scheduler_loop
from .services.scan_runner import resume_orphans


app = FastAPI(title="Pentora API", version="0.1.0")

# CORS: always allow the configured frontend, localhost dev, plus any *.github.io
# / *.vercel.app / *.pages.dev / *.trycloudflare.com so demo hosts Just Work.
_STATIC_ORIGINS = [
    settings.frontend_url,
    "http://localhost:3001",
    "http://localhost:3000",
]
_ORIGIN_REGEX = r"^https://[a-zA-Z0-9-]+\.(github\.io|vercel\.app|pages\.dev|trycloudflare\.com|hf\.space)$"

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o for o in _STATIC_ORIGINS if o],
    allow_origin_regex=_ORIGIN_REGEX,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    init_db()
    await resume_orphans()
    asyncio.create_task(scheduler_loop())


@app.get("/healthz")
def healthz():
    return {"ok": True, "dev_mode": settings.dev_mode}


app.include_router(me.router)
app.include_router(org.router)
app.include_router(targets.router)
app.include_router(scans.router)
app.include_router(apikeys.router)
app.include_router(billing.router)
