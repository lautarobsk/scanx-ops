from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Contractor
from app.schemas import ContractorCreate, ContractorResponse

router = APIRouter(prefix="/api/v1/contractors", tags=["Contratistas"])


@router.post("/", response_model=ContractorResponse, status_code=status.HTTP_201_CREATED)
def create_contractor(payload: ContractorCreate, db: Session = Depends(get_db)):
    exists = db.query(Contractor).filter(Contractor.cuit == payload.cuit).first()
    if exists:
        raise HTTPException(status_code=400, detail="Ya existe un contratista con ese CUIT")
    contractor = Contractor(**payload.model_dump())
    db.add(contractor)
    db.commit()
    db.refresh(contractor)
    return contractor


@router.get("/", response_model=list[ContractorResponse])
def list_contractors(db: Session = Depends(get_db)):
    return db.query(Contractor).all()