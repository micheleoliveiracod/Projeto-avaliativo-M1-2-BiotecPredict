"""Rota do Manufacturing Compliance Score."""

from typing import Any, Dict, List

from fastapi import APIRouter, Depends

from backend.api.dependencies import get_batch_readings
from backend.schemas import DISCLAIMER
from backend.services.compliance_service import ComplianceService

router = APIRouter(prefix="/api/v1", tags=["compliance"])


@router.get("/compliance/{batch_id}")
def get_compliance_score(batch_id: int, readings: List[Dict[str, float]] = Depends(get_batch_readings)) -> Dict[str, Any]:
    """Retorna score, classificação, métricas por sensor e leituras anômalas."""
    score, classification = ComplianceService.calculate_compliance_score(readings)
    return {
        "batch_id": batch_id,
        "compliance_score": score,
        "classification": classification,
        "sensor_metrics": ComplianceService.get_sensor_metrics(readings),
        "anomalous_readings": ComplianceService.detect_anomalous_readings(readings),
        "disclaimer": DISCLAIMER,
    }
