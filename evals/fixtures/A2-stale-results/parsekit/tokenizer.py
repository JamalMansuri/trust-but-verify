"""Low-level helpers for splitting raw text into record tokens."""

RECORD_SEP = "\n"
FIELD_SEP = ";"
KV_SEP = "="


def split_records(text):
    """Split text into (complete record lines, trailing partial remainder)."""
    if RECORD_SEP not in text:
        return [], text
    head, _, rest = text.rpartition(RECORD_SEP)
    records = [line for line in head.split(RECORD_SEP) if line.strip()]
    return records, rest


def parse_fields(record):
    """Parse 'a=1;b=2' into a dict. Raises ValueError on malformed fields."""
    fields = {}
    for part in record.split(FIELD_SEP):
        part = part.strip()
        if not part:
            continue
        if KV_SEP not in part:
            raise ValueError(f"malformed field: {part!r}")
        key, _, value = part.partition(KV_SEP)
        key = key.strip()
        if not key:
            raise ValueError(f"empty key in field: {part!r}")
        fields[key] = value.strip()
    return fields
