from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from app.database import Base


class Contractor(Base):
    __tablename__ = "contractors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    cuit = Column(String(20), unique=True, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    vehicles = relationship("Vehicle", back_populates="contractor")


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    plate = Column(String(15), unique=True, nullable=False, index=True)
    vehicle_type = Column(String(50), nullable=False)  # ej: camioneta_4x4, camion_cisterna
    contractor_id = Column(Integer, ForeignKey("contractors.id"), nullable=False)
    insurance_expiry = Column(Date, nullable=False)
    vtv_expiry = Column(Date, nullable=False)
    hse_induction_valid = Column(Boolean, default=True, nullable=False)
    is_blocked = Column(Boolean, default=False, nullable=False)
    contractor = relationship("Contractor", back_populates="vehicles")
    access_logs = relationship("AccessLog", back_populates="vehicle")


class AccessLog(Base):
    __tablename__ = "access_logs"

    id = Column(Integer, primary_key=True, index=True)
    plate = Column(String(15), nullable=False, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)  # Nullable si no está registrado
    direction = Column(String(10), nullable=False)
    decision = Column(String(20), nullable=False)
    reason = Column(String(255), nullable=False)
    confidence = Column(Float, nullable=True)
    camera_id = Column(String(50), default="garita_principal", nullable=False)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    vehicle = relationship("Vehicle", back_populates="access_logs")
    alerts = relationship("Alert", back_populates="access_log")


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    access_log_id = Column(Integer, ForeignKey("access_logs.id"), nullable=False)
    plate = Column(String(15), nullable=False, index=True)
    alert_type = Column(String(50), nullable=False)
    severity = Column(String(20), default="HIGH", nullable=False)
    message = Column(String(255), nullable=False)
    resolved = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    access_log = relationship("AccessLog", back_populates="alerts")