"""Modelo RandomForest que classifica o risco pelo número de sensores fora da faixa aceitável."""

from itertools import product
from typing import Dict, List, Tuple

import numpy as np
from sklearn.ensemble import RandomForestClassifier

from backend.sensors import SENSOR_RANGES, SENSORS, exceeds_tolerance


class MLModel:
    """Treina na inicialização com todas as combinações de sensores dentro e fora da faixa."""

    FEATURES = list(SENSORS)
    RISK_CLASSES = {0: "LOW_RISK", 1: "MEDIUM_RISK", 2: "HIGH_RISK"}
    SAMPLES_PER_COMBINATION = 50

    def __init__(self):
        combinations = np.array(list(product((0, 1), repeat=len(self.FEATURES))))
        X = np.repeat(combinations, self.SAMPLES_PER_COMBINATION, axis=0)
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X, self._label(X))

    @staticmethod
    def _label(X: np.ndarray) -> np.ndarray:
        """Regra de negócio: 0 sensores fora = LOW, 1-2 = MEDIUM, 3 ou mais = HIGH."""
        return np.digitize(X.sum(axis=1), [1, 3])

    @staticmethod
    def _extract_features(sensor_readings: List[Dict]) -> List[int]:
        """Indica, por sensor, se as leituras fora da faixa aceitável passam da tolerância."""
        total = len(sensor_readings)
        return [
            int(exceeds_tolerance(sensor_range.count_out_of_range(r[name] for r in sensor_readings), total))
            for name, sensor_range in SENSOR_RANGES.items()
        ]

    def predict(self, sensor_readings: List[Dict]) -> Tuple[str, float]:
        """Retorna a classe de risco e a confiança (0-1)."""
        if not sensor_readings:
            raise ValueError("Nenhuma leitura para avaliar")

        probabilities = self.model.predict_proba([self._extract_features(sensor_readings)])[0]
        prediction = int(probabilities.argmax())
        return self.RISK_CLASSES[prediction], round(float(probabilities[prediction]), 3)

    def get_feature_importance(self) -> Dict[str, float]:
        return {name: round(float(value), 4) for name, value in zip(self.FEATURES, self.model.feature_importances_)}
