"""Manufacturing Compliance Score: qualidade do lote pela proximidade da faixa ideal."""

from statistics import fmean
from typing import Dict, List, Tuple

from backend.sensors import SENSOR_RANGES, SensorRange, exceeds_tolerance


class ComplianceService:
    """Cálculo determinístico do score (0-100)."""

    @staticmethod
    def calculate_compliance_score(sensor_readings: List[Dict]) -> Tuple[float, str]:
        """Média das notas por leitura em cada sensor e, depois, média entre os sensores."""
        if not sensor_readings:
            return 0.0, "CRITICAL"

        sensor_scores = [
            fmean(ComplianceService._score_reading(reading[name], sensor_range) for reading in sensor_readings)
            for name, sensor_range in SENSOR_RANGES.items()
        ]
        score = round(fmean(sensor_scores), 2)
        return score, ComplianceService._classify_score(score)

    @staticmethod
    def _score_reading(value: float, sensor_range: SensorRange) -> float:
        """Nota de uma leitura: 90-100 na faixa ideal, 60-90 na aceitável, 0 fora dela."""
        if not sensor_range.is_acceptable(value):
            return 0.0

        ideal_min, ideal_max = sensor_range.ideal_min, sensor_range.ideal_max
        if ideal_min <= value <= ideal_max:
            center, half_width = (ideal_min + ideal_max) / 2, (ideal_max - ideal_min) / 2
            return 100 - 10 * abs(value - center) / half_width
        if value < ideal_min:
            return 90 - 30 * (ideal_min - value) / (ideal_min - sensor_range.min_value)
        return 90 - 30 * (value - ideal_max) / (sensor_range.max_value - ideal_max)

    @staticmethod
    def _classify_score(score: float) -> str:
        if score >= 80:
            return "ACCEPTABLE"
        if score >= 45:
            return "WARNING"
        return "CRITICAL"

    @staticmethod
    def get_sensor_metrics(sensor_readings: List[Dict]) -> Dict[str, Dict]:
        """Média, extremos, faixas de referência e leituras fora da faixa por sensor."""
        metrics = {}
        for name, sensor_range in SENSOR_RANGES.items():
            values = [reading[name] for reading in sensor_readings]
            out_of_range = sensor_range.count_out_of_range(values)
            metrics[name] = {
                "average": round(fmean(values), 2),
                "min": round(min(values), 2),
                "max": round(max(values), 2),
                "ideal_min": sensor_range.ideal_min,
                "ideal_max": sensor_range.ideal_max,
                "acceptable_min": sensor_range.min_value,
                "acceptable_max": sensor_range.max_value,
                "count": len(values),
                "out_of_range": out_of_range,
                "exceeds_tolerance": exceeds_tolerance(out_of_range, len(values)),
            }
        return metrics

    @staticmethod
    def detect_anomalous_readings(sensor_readings: List[Dict]) -> Dict:
        """Conta leituras fora da faixa aceitável. Informativo: não altera o score."""
        by_sensor = {
            name: sensor_range.count_out_of_range(reading[name] for reading in sensor_readings)
            for name, sensor_range in SENSOR_RANGES.items()
        }
        readings_with_anomaly = sum(
            any(not sensor_range.is_acceptable(reading[name]) for name, sensor_range in SENSOR_RANGES.items())
            for reading in sensor_readings
        )
        return {
            "total_readings": len(sensor_readings),
            "readings_with_anomaly": readings_with_anomaly,
            "by_sensor": {name: count for name, count in by_sensor.items() if count},
        }
