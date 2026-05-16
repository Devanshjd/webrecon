from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import init_db
from .routers import me, targets, scans, apikeys, billing


app = FastAPI(title="Pentora API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3001", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/healthz")
def healthz():
    return {"ok": True, "dev_mode": settings.dev_mode}


app.include_router(me.router)
app.include_router(targets.router)
app.include_router(scans.router)
app.include_router(apikeys.router)
app.include_router(billing.router)
