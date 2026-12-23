from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from app.database import Base, engine
from app.routers import contractors, detections, vehicles

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Garita API",
    description="Sistema de control de accesos y flota para operaciones mineras",
    version="0.2.0",
)

app.include_router(contractors.router)
app.include_router(vehicles.router)
app.include_router(detections.router)


@app.get("/health", tags=["Sistema"])
def health_check():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database error: {str(e)}")