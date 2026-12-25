"""Validação das leituras contra os limites físicos dos sensores."""

from typing import Dict, List, Tuple

from backend.sensors import SENSOR_RANGES


class DataValidator:
    """Descarta leituras fisicamente impossíveis, inclusive NaN e infinito."""

    @staticmethod
    def validate_row(row: Dict[str, float]) -> List[str]:
        """Retorna os erros da leitura; lista vazia se for válida."""
        return [
            f"{name}: valor {row[name]} fora do range [{sensor_range.physical_min}, {sensor_range.physical_max}]"
            for name, sensor_range in SENSOR_RANGES.items()
            if not sensor_range.is_physical(row[name])
        ]

    @staticmethod
    def validate_batch(rows: List[Dict[str, float]]) -> Tuple[List[Dict[str, float]], List[str]]:
        """Retorna as leituras válidas e um aviso por leitura descartada."""
        valid_rows, warnings = [], []
        for number, row in enumerate(rows, start=1):
            errors = DataValidator.validate_row(row)
            if errors:
                warnings.append(f"Leitura {number} descartada: {'; '.join(errors)}")
            else:
                valid_rows.append(row)
        return valid_rows, warnings
