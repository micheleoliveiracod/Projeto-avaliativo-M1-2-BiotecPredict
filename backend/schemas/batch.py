"""Schemas de lote e de entrada de sensores."""

from datetime import datetime, timezone
from typing import Annotated, List, Optional

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, create_model

from backend.sensors import SENSOR_RANGES

DISCLAIMER = (
    "Esta análise é baseada em dados históricos de manufatura. Não constitui recomendação de ação. "
    "A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação."
)

# O banco grava UTC sem fuso; a API sempre informa o fuso.
UTCDatetime = Annotated[datetime, AfterValidator(lambda value: value if value.tzinfo else value.replace(tzinfo=timezone.utc))]


class BatchResponse(BaseModel):
    """Lote processado."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    upload_date: UTCDatetime
    status: str
    compliance_score: Optional[float] = Field(None, ge=0, le=100)
    risk_prediction: Optional[str] = Field(None, description="LOW_RISK, MEDIUM_RISK ou HIGH_RISK")


class UploadResponse(BatchResponse):
    """Lote processado e resumo das leituras descartadas."""

    rows_read: int
    rows_discarded: int
    warnings: List[str]
    disclaimer: str = DISCLAIMER


class SensorReadingResponse(BaseModel):
    """Leitura persistida."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    temperature: float
    ph: float
    dissolved_oxygen: float
    pressure: float
    agitator_speed: float
    recorded_at: UTCDatetime


class BatchSensorsResponse(BaseModel):
    """Leituras de um lote."""

    batch_id: int
    count: int
    readings: List[SensorReadingResponse]


SensorInput = create_model(
    "SensorInput",
    __doc__="Leitura avulsa: os cinco sensores são obrigatórios e respeitam os limites físicos.",
    **{
        name: (float, Field(ge=sensor_range.physical_min, le=sensor_range.physical_max, allow_inf_nan=False))
        for name, sensor_range in SENSOR_RANGES.items()
    },
)
