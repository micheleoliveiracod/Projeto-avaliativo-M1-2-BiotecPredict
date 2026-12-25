"""Confere os resultados tabelados em tests/fixtures/csv/README.md."""

from pathlib import Path

import pytest

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "csv"

EXPECTED = {
    "control/valid_ideal.csv": (97.0, "ACCEPTABLE", "LOW_RISK"),
    "control/valid_acceptable.csv": (80.31, "ACCEPTABLE", "LOW_RISK"),
    "control/valid_boundary.csv": (12.19, "CRITICAL", "HIGH_RISK"),
    "control/single_sensor_out_ph.csv": (79.65, "WARNING", "MEDIUM_RISK"),
    "control/two_sensors_out.csv": (59.76, "WARNING", "MEDIUM_RISK"),
    "control/four_sensors_out.csv": (19.91, "CRITICAL", "HIGH_RISK"),
    "control/five_sensors_out.csv": (0.0, "CRITICAL", "HIGH_RISK"),
    "control/boundary_acceptable_warning_high.csv": (81.0, "ACCEPTABLE", "LOW_RISK"),
    "control/boundary_acceptable_warning_low.csv": (79.19, "WARNING", "LOW_RISK"),
    "control/boundary_warning_critical_high.csv": (45.17, "WARNING", "MEDIUM_RISK"),
    "control/boundary_warning_critical_low.csv": (44.81, "CRITICAL", "MEDIUM_RISK"),
    "control/batch_sensor_low_risk.csv": (92.39, "ACCEPTABLE", "LOW_RISK"),
    "control/batch_sensor_medium_risk.csv": (63.91, "WARNING", "MEDIUM_RISK"),
    "control/batch_sensor_high_risk.csv": (0.0, "CRITICAL", "HIGH_RISK"),
    "bugs/warning_zone.csv": (69.48, "WARNING", "LOW_RISK"),
    "bugs/critical_zone.csv": (0.0, "CRITICAL", "HIGH_RISK"),
    "bugs/single_sensor_out_temperature.csv": (79.6, "WARNING", "MEDIUM_RISK"),
    "bugs/three_sensors_out.csv": (39.84, "CRITICAL", "HIGH_RISK"),
    "bugs/outlier_masked_by_average.csv": (95.48, "ACCEPTABLE", "LOW_RISK"),
    "bugs/rounding_boundary_inconsistency.csv": (45.0, "WARNING", "MEDIUM_RISK"),
    "performance/valid_large_500rows.csv": (94.97, "ACCEPTABLE", "LOW_RISK"),
}


def _upload(client, path: Path):
    return client.post("/api/v1/upload", files={"file": (path.name, path.read_bytes(), "text/csv")})


def test_every_accepted_fixture_is_covered():
    files = {path.relative_to(FIXTURES).as_posix() for path in FIXTURES.glob("*/*.csv")}

    assert {name for name in files if not name.startswith("rejected/")} == set(EXPECTED)


@pytest.mark.parametrize("name, expected", EXPECTED.items())
def test_documented_result(client, name, expected):
    batch = _upload(client, FIXTURES / name).json()
    compliance = client.get(f"/api/v1/compliance/{batch['id']}").json()

    assert (batch["compliance_score"], compliance["classification"], batch["risk_prediction"]) == expected
    assert compliance["compliance_score"] == batch["compliance_score"]


@pytest.mark.parametrize("path", sorted((FIXTURES / "rejected").glob("*.csv")), ids=lambda path: path.name)
def test_rejected_fixture(client, path):
    assert _upload(client, path).status_code == 400
    assert client.get("/api/v1/batches").json() == []
