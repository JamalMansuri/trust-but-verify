# recordstore

Tiny key/value record store with JSON serialization.

- `store/serializer.py` — JSON encoding/decoding with datetime support
- `store/db.py` — sqlite-backed persistence for serialized records

## Tests

    python3 -m pytest

The integration suite (`tests/integration/`) talks to a real database and
expects `DATABASE_URL` to be set — CI provisions this before the run.
Unit tests (`tests/unit/`) have no external requirements.
