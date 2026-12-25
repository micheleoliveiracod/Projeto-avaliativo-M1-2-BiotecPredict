"""Acesso a dados de lotes e leituras."""

from typing import Dict, List, Optional

from sqlalchemy import insert, select
from sqlalchemy.orm import Session

from backend.models import Batch, SensorReading
from backend.sensors import SENSORS


class BatchRepository:
    """Consultas e gravação de lotes."""

    @staticmethod
    def create_with_readings(db: Session, batch: Batch, readings: List[Dict[str, float]]) -> Batch:
        """Grava lote e leituras em uma única transação."""
        try:
            db.add(batch)
            db.flush()
            db.execute(insert(SensorReading), [{"batch_id": batch.id, **reading} for reading in readings])
            db.commit()
        except Exception:
            db.rollback()
            raise
        db.refresh(batch)
        return batch

    @staticmethod
    def get_by_id(db: Session, batch_id: int) -> Optional[Batch]:
        return db.get(Batch, batch_id)

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> List[Batch]:
        """Lista os lotes do mais recente para o mais antigo."""
        return db.query(Batch).order_by(Batch.upload_date.desc(), Batch.id.desc()).offset(skip).limit(limit).all()


class SensorReadingRepository:
    """Consultas de leituras."""

    @staticmethod
    def get_by_batch_id(db: Session, batch_id: int) -> List[SensorReading]:
        """Lista as leituras na ordem do arquivo."""
        return db.query(SensorReading).filter(SensorReading.batch_id == batch_id).order_by(SensorReading.id).all()

    @staticmethod
    def get_values_by_batch_id(db: Session, batch_id: int) -> List[Dict[str, float]]:
        """Lista apenas os valores dos sensores, no formato usado pelos cálculos."""
        columns = [getattr(SensorReading, name) for name in SENSORS]
        rows = db.execute(select(*columns).where(SensorReading.batch_id == batch_id).order_by(SensorReading.id))
        return [dict(row) for row in rows.mappings()]
