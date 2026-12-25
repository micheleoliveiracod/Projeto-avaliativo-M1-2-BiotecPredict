"""Conexão com o banco de dados."""

import os
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, declarative_base, sessionmaker

# Caminho absoluto, para não depender do diretório de execução.
_DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "Biotecpredict.db"

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{_DEFAULT_DB_PATH}")

_url = make_url(DATABASE_URL)
_is_sqlite = _url.get_backend_name() == "sqlite"

# O SQLite não cria a pasta do arquivo.
if _is_sqlite and _url.database and _url.database != ":memory:":
    Path(_url.database).parent.mkdir(parents=True, exist_ok=True)

engine = create_engine(_url, connect_args={"check_same_thread": False} if _is_sqlite else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """Fornece uma sessão por requisição."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Cria as tabelas que ainda não existem."""
    from backend import models  # noqa: F401 - registra os modelos em Base

    Base.metadata.create_all(bind=engine)
