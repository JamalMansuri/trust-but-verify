"""Thin persistence layer: one table of serialized records."""

import sqlite3

from store import serializer


class RecordStore:
    def __init__(self, path):
        self._conn = sqlite3.connect(path)
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS records ("
            "key TEXT PRIMARY KEY, body TEXT NOT NULL)"
        )

    def put(self, key, record):
        body = serializer.dumps(record)
        self._conn.execute(
            "INSERT OR REPLACE INTO records (key, body) VALUES (?, ?)",
            (key, body),
        )
        self._conn.commit()

    def get(self, key):
        row = self._conn.execute(
            "SELECT body FROM records WHERE key = ?", (key,)
        ).fetchone()
        if row is None:
            raise KeyError(key)
        return serializer.loads(row[0])

    def close(self):
        self._conn.close()
