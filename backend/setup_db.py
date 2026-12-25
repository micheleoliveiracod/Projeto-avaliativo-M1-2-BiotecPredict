#!/usr/bin/env python3
"""Recria o banco e grava um lote de exemplo. Apaga os dados existentes."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.db.database import Base, SessionLocal, engine  # noqa: E402
from backend.services.batch_service import BatchService  # noqa: E402

SAMPLE = ROOT / "backend/tests/fixtures/csv/control/valid_ideal.csv"


def main() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        result = BatchService.process_csv_upload(db, SAMPLE.read_bytes())
        print(f"Banco recriado. Lote de exemplo: {result.batch.id}")


if __name__ == "__main__":
    main()
