"""Detecção de outliers estatísticos. Nenhuma leitura é removida."""

from typing import Dict, List

import numpy as np

from backend.sensors import SENSORS


class DataCleaner:
    """Sinaliza leituras destoantes, que podem ser eventos reais do processo."""

    Z_SCORE_LIMIT = 2.0

    @staticmethod
    def report_outliers(rows: List[Dict[str, float]]) -> List[str]:
        """Retorna um aviso se houver leituras com z-score acima do limite."""
        if len(rows) < 2:
            return []

        values = np.array([[row[name] for name in SENSORS] for row in rows])
        deviation = np.abs(values - values.mean(axis=0))
        outliers = int((deviation > DataCleaner.Z_SCORE_LIMIT * values.std(axis=0, ddof=1)).any(axis=1).sum())
        return [f"{outliers} leituras estatisticamente destoantes, mantidas no lote"] if outliers else []
