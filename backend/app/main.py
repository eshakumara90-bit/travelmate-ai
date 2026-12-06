"""TravelMate AI – Advanced Edition FastAPI Entrypoint."""
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .database import Base, SessionLocal, engine
from .ml.predictor import ml_service
from .routers import (
    accommodations_transport,
    analytics,
    auth,
    budget_expenses,
    collaboration,
    destinations,
    notifications_admin,
    rag_chat,
    trips,
    weather_safety,
)
from .security import enforce_rate_limit
from .seed_data import seed_database

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("travelmate")

STATIC_DIR = Path(__file__).resolve().parent / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Create tables, seed initial dataset, and warm up ML models on startup."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    ml_service.ensure_loaded()
    logger.info("TravelMate AI initialized: database seeded and ML models loaded.")
    yield


app = FastAPI(
    title=settings.app_name,
    description="AI-Powered Intelligent Travel Planning, Personalization & Management Platform",
    version="2.0.0",
    lifespan=lifespan,
    dependencies=[Depends(enforce_rate_limit)],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, exc: Exception):
    logger.exception("Unhandled server error: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error. Please try again."})


@app.get("/api/health", tags=["System"])
def health_check():
    return {"status": "healthy", "app": settings.app_name, "version": "2.0.0"}


# Register all modular routers
app.include_router(auth.router)
app.include_router(destinations.router)
app.include_router(trips.router)
app.include_router(budget_expenses.router)
app.include_router(accommodations_transport.router)
app.include_router(rag_chat.router)
app.include_router(weather_safety.router)
app.include_router(collaboration.router)
app.include_router(analytics.router)
app.include_router(notifications_admin.router)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
def serve_spa():
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"message": "TravelMate AI API is running. Visit /docs for Swagger UI."}
