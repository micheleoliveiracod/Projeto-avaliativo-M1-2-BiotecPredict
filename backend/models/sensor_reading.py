"""Leitura dos sensores do biorreator."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship

from backend.db.database import Base


class SensorReading(Base):
    """Modelo SQLAlchemy para leituras de sensores."""

    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(Integer, ForeignKey("batches.id"), nullable=False)
    temperature = Column(Float, nullable=False)  # °C
    ph = Column(Float, nullable=False)  # pH
    dissolved_oxygen = Column(Float, nullable=False)  # %
    pressure = Column(Float, nullable=False)  # bar
    agitator_speed = Column(Float, nullable=False)  # RPM
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    batch = relationship("Batch", back_populates="sensor_readings")

    def __repr__(self):
        return f"<SensorReading(batch_id={self.batch_id}, temp={self.temperature}°C, pH={self.ph})>"
