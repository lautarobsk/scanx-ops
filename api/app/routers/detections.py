from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Alert
from app.schemas import AlertResponse, DetectionRequest, DetectionResponse
from app.services.access_rules import evaluate_access

router = APIRouter(prefix="/api/v1", tags=["Garita y Alertas"])


@router.post("/detections", response_model=DetectionResponse)
def register_detection(payload: DetectionRequest, db: Session = Depends(get_db)):
    return evaluate_access(db, payload)


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(only_open: bool = True, db: Session = Depends(get_db)):
    query = db.query(Alert)
    if only_open:
        query = query.filter(Alert.resolved.is_(False))
    return query.order_by(Alert.created_at.desc()).limit(50).all()