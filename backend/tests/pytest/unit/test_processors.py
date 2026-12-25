"""Testes de leitura, validação e detecção de outliers."""

import math

import pytest

from backend.processors import CSVProcessor, DataCleaner, DataValidator

HEADER = "temperature,ph,dissolved_oxygen,pressure,agitator_speed\n"
ROW = {"temperature": 25.0, "ph": 7.0, "dissolved_oxygen": 87.0, "pressure": 5.0, "agitator_speed": 260.0}


@pytest.mark.parametrize(
    "content",
    [
        (HEADER + "25,7,87,5,260\n").encode(),
        (HEADER + "25,7,87,5,260\n").encode("utf-8-sig"),
        (HEADER + "25,7,87,5,260\n,,,,\n\n").encode(),
        "temperatura;ph;oxigenio_dissolvido;pressão;rpm\n25,0;7,0;87,0;5,0;260\n".encode("cp1252"),
    ],
    ids=["utf-8", "bom", "linhas-em-branco", "excel-pt-br"],
)
def test_accepts_supported_formats(content):
    assert CSVProcessor.process(content) == [ROW]


@pytest.mark.parametrize(
    "content, message",
    [
        (b"", "vazio"),
        (HEADER.encode(), "Nenhuma linha"),
        (b"temperature,ph\n25,7\n", "dissolved_oxygen, pressure, agitator_speed"),
        ((HEADER + "abc,7,87,5,260\n").encode(), "Linha 2: valor inválido em temperature"),
        ((HEADER + "25,7,87\n").encode(), "Linha 2: valor inválido em pressure"),
        (b"\x89PNG\r\n\x81\xff", "Codificação"),
    ],
)
def test_rejects_malformed_csv(content, message):
    with pytest.raises(ValueError, match=message):
        CSVProcessor.process(content)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf, 19.9, 45.1])
def test_discards_impossible_reading_and_keeps_the_rest(value):
    valid_rows, warnings = DataValidator.validate_batch([{**ROW, "temperature": value}, ROW])

    assert valid_rows == [ROW]
    assert len(warnings) == 1
    assert warnings[0].startswith("Leitura 1 descartada: temperature")


def test_outliers_are_reported():
    assert DataCleaner.report_outliers([ROW] * 9 + [{**ROW, "temperature": 44.0}])
    assert DataCleaner.report_outliers([ROW] * 10) == []
    assert DataCleaner.report_outliers([ROW]) == []
