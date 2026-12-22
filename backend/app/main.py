
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from pathlib import Path

from app.database.session import engine
from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.reports import router as reports_router
from app.api.reference_data import router as reference_data_router
from app.api.departments import router as departments_router
from app.api.issues import router as issues_router
from app.api.assignments import router as assignments_router
from app.api.intelligence import router as intelligence_router
from app.api.audit_logs import router as audit_logs_router
from app.api.notifications import router as notifications_router

app = FastAPI(
    title="CivicSignal API",
    description="Community Problem Discovery and Prioritization System",
    version="0.1.0",
)

# Serve uploaded report photographs.
UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app.mount(
    "/uploads",
    StaticFiles(directory=UPLOAD_DIR),
    name="uploads",
)

# Register API routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(reports_router)
app.include_router(reference_data_router)
app.include_router(departments_router)
app.include_router(issues_router)
app.include_router(intelligence_router)
app.include_router(assignments_router)
app.include_router(audit_logs_router)
app.include_router(notifications_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to CivicSignal API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "CivicSignal Backend",
    }


@app.get("/health/database")
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
        }

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {exc}",
        ) from exc
