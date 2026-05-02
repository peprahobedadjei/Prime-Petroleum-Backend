# main.py
"""
Prime Petroleum – FastAPI Backend
==================================
Run locally:   uvicorn main:app --reload --port 8000
Docs:          http://localhost:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from core.config import get_settings
from routers import auth, education, simulation, business
from dotenv import load_dotenv
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"✅ {settings.app_name} API starting up – env: {settings.app_env}")
    yield
    print("👋 API shutting down")


app = FastAPI(
    title="Prime Petroleum API",
    description="Backend for the Prime Petroleum Android app – simulation, education, business.",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS (allow Flutter app to connect) ───────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(education.router)
app.include_router(simulation.router)
app.include_router(business.router)

load_dotenv()

@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "app": settings.app_name, "version": "1.0.0"}


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}
