"""Unit tests for store.serializer."""

import json
from datetime import datetime, timedelta, timezone

import pytest

from store import serializer


def roundtrip(record):
    return serializer.loads(serializer.dumps(record))


def test_roundtrip_scalars():
    record = {"name": "batch-7", "count": 3, "ratio": 0.5, "ok": True, "note": None}
    assert roundtrip(record) == record


def test_roundtrip_nested_structures():
    record = {"meta": {"tags": ["a", "b"], "depth": {"level": 2}}, "items": [1, 2, 3]}
    assert roundtrip(record) == record


def test_empty_record_roundtrip():
    assert roundtrip({}) == {}


def test_naive_datetime_roundtrip():
    dt = datetime(2024, 3, 9, 18, 30, 15)
    assert roundtrip({"created": dt})["created"] == dt


def test_microseconds_preserved():
    dt = datetime(2024, 3, 9, 18, 30, 15, 123456)
    assert roundtrip({"created": dt})["created"].microsecond == 123456


def test_datetime_in_list():
    dt = datetime(2024, 3, 9, 18, 30, 15)
    assert roundtrip({"stamps": [dt, dt]})["stamps"] == [dt, dt]


def test_dumps_returns_json_string():
    out = serializer.dumps({"created": datetime(2024, 3, 9)})
    assert isinstance(out, str)
    json.loads(out)  # must be plain valid JSON


def test_loads_invalid_json_raises():
    with pytest.raises(ValueError):
        serializer.loads("not json {")


def test_utc_datetime_keeps_tzinfo():
    dt = datetime(2024, 3, 9, 18, 30, 15, tzinfo=timezone.utc)
    loaded = roundtrip({"created": dt})["created"]
    assert loaded.tzinfo is not None
    assert loaded == dt


def test_offset_timezone_preserved():
    tz = timezone(timedelta(hours=5, minutes=30))
    dt = datetime(2024, 3, 9, 18, 30, 15, tzinfo=tz)
    loaded = roundtrip({"created": dt})["created"]
    assert loaded.utcoffset() == timedelta(hours=5, minutes=30)
