"""Dependências compartilhadas entre as rotas."""

from typing import Dict, List

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from backend.db.database import get_db
from backend.db.repository import BatchRepository, SensorReadingRepository
from backend.models import Batch


def get_batch_or_404(batch_id: int, db: Session = Depends(get_db)) -> Batch:
    batch = BatchRepository.get_by_id(db, batch_id)
    if not batch:
        raise HTTPException(status_code=404, detail=f"Batch {batch_id} não encontrado")
    return batch


def get_batch_readings(batch: Batch = Depends(get_batch_or_404), db: Session = Depends(get_db)) -> List[Dict[str, float]]:
    readings = SensorReadingRepository.get_values_by_batch_id(db, batch.id)
    if not readings:
        raise HTTPException(status_code=404, detail=f"Nenhuma leitura de sensor para batch {batch.id}")
    return readings
