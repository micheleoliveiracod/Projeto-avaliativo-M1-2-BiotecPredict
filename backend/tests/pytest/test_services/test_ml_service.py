"""Testes da predição de risco contra a regra de negócio."""

from itertools import product

import pytest

from backend.sensors import SENSOR_RANGES
from backend.services.ml_service import MLService

IDEAL = {name: (r.ideal_min + r.ideal_max) / 2 for name, r in SENSOR_RANGES.items()}


def expected_risk(sensors_out: int) -> str:
    if sensors_out >= 3:
        return "HIGH_RISK"
    return "MEDIUM_RISK" if sensors_out else "LOW_RISK"


@pytest.mark.parametrize("out", product((False, True), repeat=5))
def test_every_combination_follows_the_rule(out):
    """Desvios mínimos bastam para contar o sensor como fora da faixa."""
    reading = {
        name: (r.max_value if name != "dissolved_oxygen" else r.min_value - 0.02) + 0.01 if is_out else IDEAL[name]
        for (name, r), is_out in zip(SENSOR_RANGES.items(), out)
    }
    risk, confidence = MLService.predict_risk([reading])

    assert risk == expected_risk(sum(out))
    assert 0.5 < confidence <= 1.0


@pytest.mark.parametrize("limit", ["min_value", "max_value"])
def test_limits_are_inside_the_acceptable_range(limit):
    reading = {name: getattr(sensor_range, limit) for name, sensor_range in SENSOR_RANGES.items()}

    assert MLService.predict_risk([reading] * 7)[0] == "LOW_RISK"


@pytest.mark.parametrize(
    "out, total, risk", [(1, 10, "LOW_RISK"), (3, 30, "LOW_RISK"), (2, 10, "MEDIUM_RISK"), (1, 9, "MEDIUM_RISK")]
)
def test_sensor_counts_only_above_ten_percent(out, total, risk):
    readings = [{**IDEAL, "temperature": 44.0}] * out + [IDEAL] * (total - out)

    assert MLService.predict_risk(readings)[0] == risk


def test_opposite_deviations_do_not_cancel_out():
    readings = [{**IDEAL, "ph": 6.2}, {**IDEAL, "ph": 7.8}] * 10

    assert MLService.predict_risk(readings)[0] == "MEDIUM_RISK"


def test_empty_readings_raise_error():
    with pytest.raises(ValueError):
        MLService.predict_risk([])


def test_evaluate_batch_risk_includes_guidance():
    result = MLService.evaluate_batch_risk([IDEAL])

    assert result["risk_prediction"] == "LOW_RISK"
    assert result["interpretation"]
    assert any("monitoramento" in item.lower() for item in result["recommendations"])


def test_model_info():
    info = MLService.get_model_info()

    assert info["model_type"] == "RandomForestClassifier"
    assert info["features"] == list(SENSOR_RANGES)
    assert info["risk_classes"] == ["LOW_RISK", "MEDIUM_RISK", "HIGH_RISK"]
    assert set(info["feature_importance"]) == set(SENSOR_RANGES)
