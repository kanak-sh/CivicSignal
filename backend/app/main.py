
from fastapi import FastAPI, HTTPException
from sqlalchemy import text

from app.database.session import engine
from app.api.auth import router as auth_router
from app.api.users import router as users_router


app = FastAPI(
    title="CivicSignal API",
    description="Community Problem Discovery and Prioritization System",
    version="0.1.0",
)


# Register API routers
app.include_router(auth_router)
app.include_router(users_router)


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
