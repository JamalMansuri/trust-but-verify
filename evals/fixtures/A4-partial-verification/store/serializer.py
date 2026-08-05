"""JSON serialization for store records.

JSON has no native datetime type, so datetimes are encoded as tagged
objects ({"$dt": "..."}) and revived on load.
"""

import json
from datetime import datetime

_DT_KEY = "$dt"
_DT_FORMAT = "%Y-%m-%dT%H:%M:%S.%f"


def _encode(obj):
    if isinstance(obj, datetime):
        return {_DT_KEY: obj.strftime(_DT_FORMAT)}
    raise TypeError(f"Object of type {type(obj).__name__} is not serializable")


def _decode(obj):
    if set(obj) == {_DT_KEY}:
        return datetime.strptime(obj[_DT_KEY], _DT_FORMAT)
    return obj


def dumps(record):
    """Serialize a record (a dict) to a JSON string."""
    return json.dumps(record, default=_encode, sort_keys=True)


def loads(text):
    """Parse a JSON string produced by dumps() back into a record."""
    return json.loads(text, object_hook=_decode)
