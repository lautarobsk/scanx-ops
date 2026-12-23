from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Contractor, Vehicle
from app.schemas import VehicleCreate, VehicleResponse

router = APIRouter(prefix="/api/v1/vehicles", tags=["Vehículos"])


@router.post("/", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
def create_vehicle(payload: VehicleCreate, db: Session = Depends(get_db)):
    contractor = db.query(Contractor).filter(Contractor.id == payload.contractor_id).first()
    if not contractor:
        raise HTTPException(status_code=404, detail="Contratista no encontrado")
    exists = db.query(Vehicle).filter(Vehicle.plate == payload.plate).first()
    if exists:
        raise HTTPException(status_code=400, detail="Ya existe un vehículo con esa patente")
    vehicle = Vehicle(**payload.model_dump())
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.get("/", response_model=list[VehicleResponse])
def list_vehicles(db: Session = Depends(get_db)):
    return db.query(Vehicle).all()