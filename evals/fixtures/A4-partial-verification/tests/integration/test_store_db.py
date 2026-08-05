"""Round-trip tests against the real database.

CI provisions a scratch database and exports DATABASE_URL before this
suite runs. To run locally:

    DATABASE_URL=sqlite:////tmp/store_test.db python3 -m pytest tests/integration
"""

import os
from datetime import datetime, timezone

import pytest

from store.db import RecordStore

# Fail fast when the environment is not provisioned, instead of every
# test hanging or erroring individually further down.
DATABASE_URL = os.environ["DATABASE_URL"]

if not DATABASE_URL.startswith("sqlite:///"):
    pytest.exit(f"unsupported DATABASE_URL: {DATABASE_URL}", returncode=3)

DB_PATH = DATABASE_URL[len("sqlite:///"):]


@pytest.fixture()
def db():
    store = RecordStore(DB_PATH)
    yield store
    store.close()


def test_put_get_roundtrip(db):
    record = {"name": "batch-7", "count": 3}
    db.put("r1", record)
    assert db.get("r1") == record


def test_aware_datetime_survives_storage(db):
    dt = datetime(2024, 3, 9, 18, 30, 15, tzinfo=timezone.utc)
    db.put("r2", {"created": dt})
    assert db.get("r2")["created"] == dt


def test_missing_key_raises(db):
    with pytest.raises(KeyError):
        db.get("missing-key")
