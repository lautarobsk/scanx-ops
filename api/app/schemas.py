from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator


def normalize_plate(value: str) -> str:
    return value.strip().upper().replace(" ", "").replace("-", "")


class ContractorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    cuit: str = Field(min_length=8, max_length=20)
    is_active: bool = True


class ContractorResponse(ContractorCreate):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class VehicleCreate(BaseModel):
    plate: str = Field(min_length=5, max_length=15)
    vehicle_type: str = Field(min_length=2, max_length=50)
    contractor_id: int
    insurance_expiry: date
    vtv_expiry: date
    hse_induction_valid: bool = True
    is_blocked: bool = False

    @field_validator("plate")
    @classmethod
    def clean_plate(cls, v: str) -> str:
        return normalize_plate(v)


class VehicleResponse(VehicleCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class DetectionRequest(BaseModel):
    plate: str = Field(min_length=5, max_length=15)
    direction: Literal["IN", "OUT"] = "IN"
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    camera_id: str = "garita_principal"

    @field_validator("plate")
    @classmethod
    def clean_plate(cls, v: str) -> str:
        return normalize_plate(v)


class DetectionResponse(BaseModel):
    access_log_id: int
    plate: str
    direction: str
    decision: Literal["APPROVED", "DENIED"]
    reason: str
    contractor_name: str | None = None
    alert_triggered: bool
    alert_types: list[str]
    timestamp: datetime


class AlertResponse(BaseModel):
    id: int
    access_log_id: int
    plate: str
    alert_type: str
    severity: str
    message: str
    resolved: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)