"""Testes de gravação e consulta de lotes."""

import pytest
from sqlalchemy.exc import IntegrityError

from backend.db.repository import BatchRepository, SensorReadingRepository
from backend.models import Batch


def test_create_with_readings_keeps_file_order(db_session, sample_sensor_readings):
    batch = BatchRepository.create_with_readings(db_session, Batch(status="COMPLETED"), sample_sensor_readings)

    readings = SensorReadingRepository.get_by_batch_id(db_session, batch.id)
    assert [reading.temperature for reading in readings] == [25.0, 25.5]


def test_failure_leaves_no_partial_batch(db_session, sample_sensor_readings):
    invalid = {**sample_sensor_readings[0], "ph": None}

    with pytest.raises(IntegrityError):
        BatchRepository.create_with_readings(db_session, Batch(status="COMPLETED"), [sample_sensor_readings[0], invalid])

    assert BatchRepository.get_all(db_session) == []


def test_get_all_returns_newest_first(db_session, sample_sensor_readings):
    ids = [
        BatchRepository.create_with_readings(db_session, Batch(status="COMPLETED"), sample_sensor_readings).id
        for _ in range(3)
    ]

    assert [batch.id for batch in BatchRepository.get_all(db_session)] == ids[::-1]


def test_get_by_id_returns_none_when_missing(db_session):
    assert BatchRepository.get_by_id(db_session, 999) is None
