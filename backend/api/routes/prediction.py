"""Rotas de predição de risco."""

from typing import Any, Dict, List

from fastapi import APIRouter, Depends

from backend.api.dependencies import get_batch_readings
from backend.schemas import DISCLAIMER, SensorInput
from backend.services.ml_service import MLService

router = APIRouter(prefix="/api/v1", tags=["prediction"])


@router.get("/prediction/{batch_id}")
def get_risk_prediction(batch_id: int, readings: List[Dict[str, float]] = Depends(get_batch_readings)) -> Dict[str, Any]:
    """Retorna risco, confiança, interpretação e recomendações de um lote."""
    return {"batch_id": batch_id, **MLService.evaluate_batch_risk(readings), "disclaimer": DISCLAIMER}


@router.get("/model/info")
def get_model_info() -> Dict[str, Any]:
    """Descreve o modelo de predição."""
    return MLService.get_model_info()


@router.post("/predict")
def predict_risk(sensor_data: SensorInput) -> Dict[str, Any]:
    """Avalia o risco de uma leitura avulsa, sem gravá-la."""
    return {**MLService.evaluate_batch_risk([sensor_data.model_dump()]), "disclaimer": DISCLAIMER}
