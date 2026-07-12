"""
Saathi — SEBI Compliance Co-Pilot
FastAPI application entry point.

Intermediary Category: Stock Brokers (including QSBs)
Regulatory Corpus: SEBI Master Circulars for Stock Brokers
Concrete Scenario: Algo Trading compliance under SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/0000013
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import create_db_and_tables
from app.routers import onboarding, circulars, checklist, evidence, receipts, dashboard, inspector


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    create_db_and_tables()
    # Ensure static dirs exist
    static_dir = os.path.join(os.path.dirname(__file__), "..", "static", "qr")
    os.makedirs(static_dir, exist_ok=True)
    yield


app = FastAPI(
    title="Saathi — SEBI Compliance Co-Pilot",
    description=(
        "Turns SEBI circulars into a plain-English checklist for stockbroker compliance teams. "
        "Intermediary: Stock Brokers. Corpus: SEBI Master Circulars."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files (QR codes)
static_path = os.path.join(os.path.dirname(__file__), "..", "static")
os.makedirs(static_path, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_path), name="static")

# Register routers
app.include_router(onboarding.router)
app.include_router(circulars.router)
app.include_router(checklist.router)
app.include_router(evidence.router)
app.include_router(receipts.router)
app.include_router(dashboard.router)
app.include_router(inspector.router)


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "Saathi",
        "intermediary": "Stock Brokers",
        "corpus": "SEBI Master Circulars for Stock Brokers",
    }
