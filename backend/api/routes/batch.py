"""Rotas de upload e consulta de lotes."""

import logging
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from backend.api.dependencies import get_batch_or_404
from backend.db.database import get_db
from backend.db.repository import BatchRepository, SensorReadingRepository
from backend.models import Batch
from backend.schemas import BatchResponse, BatchSensorsResponse, UploadResponse
from backend.services.batch_service import BatchService

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_WARNINGS = 20

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["batches"])


@router.post("/upload", response_model=UploadResponse)
def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Processa um CSV de sensores como um novo lote."""
    content = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="O arquivo é muito grande. Tamanho máximo: 10MB")

    try:
        result = BatchService.process_csv_upload(db, content)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        logger.exception("Falha ao processar upload")
        raise HTTPException(status_code=500, detail="Erro interno ao processar o arquivo") from error

    return UploadResponse(
        **BatchResponse.model_validate(result.batch).model_dump(),
        rows_read=result.rows_read,
        rows_discarded=result.rows_discarded,
        warnings=result.warnings[:MAX_WARNINGS],
    )


@router.get("/batches", response_model=List[BatchResponse])
def list_batches(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Lista os lotes, do mais recente para o mais antigo."""
    return BatchRepository.get_all(db, skip, limit)


@router.get("/batch/{batch_id}", response_model=BatchResponse)
def get_batch(batch: Batch = Depends(get_batch_or_404)):
    """Retorna um lote."""
    return batch


@router.get("/batch/{batch_id}/sensors", response_model=BatchSensorsResponse)
def get_batch_sensors(batch: Batch = Depends(get_batch_or_404), db: Session = Depends(get_db)):
    """Retorna as leituras de um lote."""
    readings = SensorReadingRepository.get_by_batch_id(db, batch.id)
    return {"batch_id": batch.id, "count": len(readings), "readings": readings}
