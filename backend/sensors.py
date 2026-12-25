"""Faixas de operação dos sensores do biorreator: fonte única do backend."""

from dataclasses import dataclass
from typing import Iterable

# Fração de leituras fora da faixa aceitável tolerada antes de o sensor contar no risco.
OUT_OF_RANGE_TOLERANCE = 0.10


@dataclass(frozen=True)
class SensorRange:
    """Limites físicos de entrada, faixa aceitável e faixa ideal de um sensor."""

    physical_min: float
    physical_max: float
    min_value: float
    max_value: float
    ideal_min: float
    ideal_max: float

    def is_physical(self, value: float) -> bool:
        return self.physical_min <= value <= self.physical_max

    def is_acceptable(self, value: float) -> bool:
        return self.min_value <= value <= self.max_value

    def count_out_of_range(self, values: Iterable[float]) -> int:
        return sum(not self.is_acceptable(value) for value in values)


SENSOR_RANGES = {
    "temperature": SensorRange(20, 45, 20.0, 30.0, 24.0, 26.0),
    "ph": SensorRange(4.0, 9.0, 6.5, 7.5, 6.8, 7.2),
    "dissolved_oxygen": SensorRange(0, 100, 70.0, 100.0, 80.0, 95.0),
    "pressure": SensorRange(0, 10, 4.5, 6.0, 4.8, 5.5),
    "agitator_speed": SensorRange(0, 500, 200, 300, 240, 280),
}

SENSORS = tuple(SENSOR_RANGES)


def exceeds_tolerance(out_of_range: int, total: int) -> bool:
    """Indica se o sensor conta como fora da faixa no lote."""
    return out_of_range / total > OUT_OF_RANGE_TOLERANCE
