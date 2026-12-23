from datetime import date
from sqlalchemy.orm import Session
from app.models import AccessLog, Alert, Vehicle
from app.schemas import DetectionRequest, DetectionResponse


def evaluate_access(db: Session, payload: DetectionRequest) -> DetectionResponse:
    vehicle = db.query(Vehicle).filter(Vehicle.plate == payload.plate).first()
    today = date.today()
    violations: list[tuple[str, str]] = []  # (alert_type, message)
    contractor_name = None

    if not vehicle:
        violations.append(("UNREGISTERED_VEHICLE", f"Patente {payload.plate} no registrada en sistema"))
    else:
        contractor_name = vehicle.contractor.name
        if vehicle.is_blocked:
            violations.append(("BLOCKED_VEHICLE", f"Vehículo {payload.plate} bloqueado por seguridad"))
        if not vehicle.contractor.is_active:
            violations.append(("INACTIVE_CONTRACTOR", f"Contratista {contractor_name} inactivo"))
        if vehicle.insurance_expiry < today:
            violations.append(("EXPIRED_INSURANCE", f"Seguro vencido el {vehicle.insurance_expiry}"))
        if vehicle.vtv_expiry < today:
            violations.append(("EXPIRED_VTV", f"VTV vencida el {vehicle.vtv_expiry}"))
        if not vehicle.hse_induction_valid:
            violations.append(("NO_HSE_INDUCTION", "Inducción HSE no vigente"))

    if violations:
        decision = "DENIED"
        reason = " | ".join(msg for _, msg in violations)
    else:
        decision = "APPROVED"
        reason = "Acceso habilitado"

    access_log = AccessLog(
        plate=payload.plate,
        vehicle_id=vehicle.id if vehicle else None,
        direction=payload.direction,
        decision=decision,
        reason=reason,
        confidence=payload.confidence,
        camera_id=payload.camera_id,
    )
    db.add(access_log)
    db.flush()  # Obtiene access_log.id antes del commit final

    for alert_type, message in violations:
        db.add(
            Alert(
                access_log_id=access_log.id,
                plate=payload.plate,
                alert_type=alert_type,
                severity="HIGH",
                message=message,
            )
        )

    db.commit()
    db.refresh(access_log)

    return DetectionResponse(
        access_log_id=access_log.id,
        plate=access_log.plate,
        direction=access_log.direction,
        decision=decision,
        reason=reason,
        contractor_name=contractor_name,
        alert_triggered=bool(violations),
        alert_types=[code for code, _ in violations],
        timestamp=access_log.timestamp,
    )