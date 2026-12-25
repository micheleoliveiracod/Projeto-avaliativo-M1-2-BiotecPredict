"""Leitura do CSV e conversão das colunas para os nomes canônicos dos sensores."""

import csv
from io import StringIO
from typing import Dict, List

from backend.sensors import SENSORS


class CSVProcessor:
    """Aceita CSV separado por vírgula ou no padrão do Excel em português (ponto e vírgula)."""

    COLUMN_ALIASES: Dict[str, str] = {
        "temperature": "temperature",
        "temp": "temperature",
        "temperatura": "temperature",
        "temperature (c)": "temperature",
        "temperature(c)": "temperature",
        "temperature_c": "temperature",
        "ph": "ph",
        "ph_value": "ph",
        "ph value": "ph",
        "ph_level": "ph",
        "dissolved_oxygen": "dissolved_oxygen",
        "dissolved oxygen": "dissolved_oxygen",
        "dissolved_o2": "dissolved_oxygen",
        "dissolved o2": "dissolved_oxygen",
        "do": "dissolved_oxygen",
        "do (%)": "dissolved_oxygen",
        "do(%)": "dissolved_oxygen",
        "oxigenio_dissolvido": "dissolved_oxygen",
        "oxygen": "dissolved_oxygen",
        "dissolvedoxygen": "dissolved_oxygen",
        "pressure": "pressure",
        "pressao": "pressure",
        "pressão": "pressure",
        "pressure (bar)": "pressure",
        "pressure(bar)": "pressure",
        "vessel_pressure": "pressure",
        "vessel pressure": "pressure",
        "agitator_speed": "agitator_speed",
        "agitator speed": "agitator_speed",
        "agitator_speed (rpm)": "agitator_speed",
        "agitator_speed(rpm)": "agitator_speed",
        "agitation_speed": "agitator_speed",
        "agitation speed": "agitator_speed",
        "agitation_rate": "agitator_speed",
        "agitation rate": "agitator_speed",
        "rpm": "agitator_speed",
        "stirrer_speed": "agitator_speed",
        "stirrer speed": "agitator_speed",
        "speed": "agitator_speed",
        "agitatorspeed": "agitator_speed",
    }

    @staticmethod
    def process(content: bytes) -> List[Dict[str, float]]:
        """Converte o arquivo em leituras. Lança ValueError se o CSV for malformado."""
        text = CSVProcessor._decode(content)
        header = text.partition("\n")[0]
        delimiter = ";" if header.count(";") > header.count(",") else ","
        reader = csv.DictReader(StringIO(text, newline=""), delimiter=delimiter)

        try:
            columns = CSVProcessor._map_columns(reader.fieldnames)
            rows = [
                CSVProcessor._parse_row(row, columns, delimiter, reader.line_num)
                for row in reader
                if any(isinstance(value, str) and value.strip() for value in row.values())
            ]
        except csv.Error as error:
            raise ValueError("Arquivo CSV malformado") from error

        if not rows:
            raise ValueError("Nenhuma linha de dados encontrada no CSV")
        return rows

    @staticmethod
    def _decode(content: bytes) -> str:
        """Lê UTF-8, com ou sem BOM, e a codificação padrão do Excel no Windows."""
        for encoding in ("utf-8-sig", "cp1252"):
            try:
                return content.decode(encoding)
            except UnicodeDecodeError:
                continue
        raise ValueError("Codificação do arquivo não reconhecida. Salve o CSV em UTF-8")

    @staticmethod
    def _map_columns(fieldnames: List[str]) -> Dict[str, str]:
        """Associa cada sensor ao nome da coluna no arquivo."""
        if not fieldnames:
            raise ValueError("Arquivo CSV vazio")

        columns: Dict[str, str] = {}
        for field in fieldnames:
            sensor = CSVProcessor.COLUMN_ALIASES.get(field.strip().lower().replace("-", "_"))
            if sensor:
                columns.setdefault(sensor, field)

        missing = [name for name in SENSORS if name not in columns]
        if missing:
            raise ValueError(f"Colunas obrigatórias faltando: {', '.join(missing)}")
        return columns

    @staticmethod
    def _parse_row(row: Dict[str, str], columns: Dict[str, str], delimiter: str, line: int) -> Dict[str, float]:
        parsed = {}
        for sensor, column in columns.items():
            value = row[column] or ""
            try:
                parsed[sensor] = float(value.replace(",", ".") if delimiter == ";" else value)
            except ValueError as error:
                raise ValueError(f"Linha {line}: valor inválido em {sensor}: '{value[:30]}'") from error
        return parsed
