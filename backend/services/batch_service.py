"""Processamento do lote: do CSV ao score e risco persistidos."""

import logging
from dataclasses import dataclass
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from backend.db.repository import BatchRepository
from backend.models import Batch
from backend.processors import CSVProcessor, DataCleaner, DataValidator
from backend.services.compliance_service import ComplianceService
from backend.services.ml_service import MLService

logger = logging.getLogger(__name__)


@dataclass
class UploadResult:
    """Lote persistido e resumo do que foi lido e descartado."""

    batch: Batch
    rows_read: int
    rows_discarded: int
    warnings: List[str]


class BatchService:
    """Orquestra o processamento de um lote."""

    @staticmethod
    def process_csv_upload(db: Session, content: bytes) -> UploadResult:
        """Processa o CSV e grava lote e leituras em uma única transação."""
        rows = CSVProcessor.process(content)
        valid_rows, warnings = DataValidator.validate_batch(rows)
        if not valid_rows:
            raise ValueError("Nenhuma linha válida após validação")
        warnings += DataCleaner.report_outliers(valid_rows)

        score, _ = ComplianceService.calculate_compliance_score(valid_rows)
        batch = Batch(
            status="COMPLETED",
            compliance_score=score,
            risk_prediction=BatchService._predict_risk(valid_rows),
        )
        BatchRepository.create_with_readings(db, batch, valid_rows)
        return UploadResult(batch, len(rows), len(rows) - len(valid_rows), warnings)

    @staticmethod
    def _predict_risk(rows: List[Dict]) -> Optional[str]:
        """O lote é concluído mesmo se a predição falhar."""
        try:
            return MLService.predict_risk(rows)[0]
        except Exception:
            logger.exception("Falha na predição de risco")
            return None
