"""Lote de manufatura processado."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String
from sqlalchemy.orm import relationship

from backend.db.database import Base


class Batch(Base):
    """Modelo SQLAlchemy para Batch de manufatura."""

    __tablename__ = "batches"
    __table_args__ = {"sqlite_autoincrement": True}  # impede reutilizar o ID de um lote excluído

    id = Column(Integer, primary_key=True, index=True)
    upload_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String(50), default="PENDING", nullable=False)
    compliance_score = Column(Float, nullable=True)
    risk_prediction = Column(String(50), nullable=True)

    sensor_readings = relationship("SensorReading", back_populates="batch", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Batch(id={self.id}, status={self.status}, compliance_score={self.compliance_score})>"
