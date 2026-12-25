"""Predição de risco do lote, com interpretação e recomendações."""

from functools import lru_cache
from typing import Dict, List, Tuple

from backend.ml.model import MLModel

INTERPRETATIONS = {
    "LOW_RISK": "Processo dentro dos parâmetros esperados. Nenhuma ação imediata necessária.",
    "MEDIUM_RISK": "Desvios moderados detectados. Recomenda-se acompanhamento próximo.",
    "HIGH_RISK": "Risco significativo de falha de processo. Intervenção recomendada.",
}

RECOMMENDATIONS = {
    "LOW_RISK": [
        "Manter monitoramento contínuo",
        "Prosseguir com processo conforme planejado",
    ],
    "MEDIUM_RISK": [
        "Aumentar frequência de leituras",
        "Investigar causa dos desvios",
        "Considerar ajuste de parâmetros",
    ],
    "HIGH_RISK": [
        "Intervenção imediata recomendada",
        "Revisar todos os parâmetros de processo",
        "Considerar interromper e re-calibrar",
        "Alertar supervisor de qualidade",
    ],
}


@lru_cache(maxsize=1)
def _get_model() -> MLModel:
    return MLModel()


class MLService:
    """Serviço de predição de risco."""

    @staticmethod
    def predict_risk(sensor_readings: List[Dict]) -> Tuple[str, float]:
        return _get_model().predict(sensor_readings)

    @staticmethod
    def evaluate_batch_risk(sensor_readings: List[Dict]) -> Dict:
        risk_class, confidence = MLService.predict_risk(sensor_readings)
        return {
            "risk_prediction": risk_class,
            "confidence_score": confidence,
            "interpretation": INTERPRETATIONS[risk_class],
            "recommendations": RECOMMENDATIONS[risk_class],
        }

    @staticmethod
    def get_model_info() -> Dict:
        model = _get_model()
        return {
            "model_type": "RandomForestClassifier",
            "n_estimators": model.model.n_estimators,
            "features": model.FEATURES,
            "risk_classes": list(model.RISK_CLASSES.values()),
            "feature_importance": model.get_feature_importance(),
        }
