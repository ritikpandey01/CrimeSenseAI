"""
CrimeSenseAI — FastAPI Entry Point
Main application server. No logic here — just wiring.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from backend.routes.dashboard import router as dashboard_router
from backend.routes.records import router as records_router
from backend.routes.map_data import router as map_router
from backend.routes.fir_parser import router as fir_router
from backend.data_loader import load_data

# ── Create App ──
app = FastAPI(
    title="CrimeSense AI",
    description="Crime Intelligence & Predictive Analytics Platform",
    version="1.0.0",
)

# ── CORS ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register Routes ──
app.include_router(dashboard_router)
app.include_router(records_router)
app.include_router(map_router)
app.include_router(fir_router)

# ── Serve Frontend ──
frontend_dir = Path(__file__).parent.parent / "frontend"
app.mount("/css", StaticFiles(directory=str(frontend_dir / "css")), name="css")
app.mount("/js", StaticFiles(directory=str(frontend_dir / "js")), name="js")


@app.get("/")
def serve_frontend():
    """Serve the main frontend HTML."""
    return FileResponse(str(frontend_dir / "index.html"))


@app.on_event("startup")
def startup_event():
    """Pre-load crime data on server start."""
    print("=" * 60)
    print("  CrimeSense AI — Starting Up")
    print("=" * 60)
    load_data()
    print("=" * 60)
    print("  ✅ Server Ready — http://localhost:8000")
    print("=" * 60)
