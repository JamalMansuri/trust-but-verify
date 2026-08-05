"""Incremental record parser for line-oriented key=value streams."""

from parsekit.tokenizer import parse_fields, split_records


class ParseError(ValueError):
    """Raised when a record cannot be parsed."""


class Parser:
    """Incremental parser.

    Push chunks of text in with feed(); complete records accumulate on
    .records and any partial trailing record is buffered until more input
    arrives (or close() is called).
    """

    def __init__(self):
        self._buffer = ""
        self.records = []

    def feed(self, chunk):
        """Consume a chunk of text. Returns the number of records completed."""
        self._buffer += chunk
        lines, self._buffer = split_records(self._buffer)
        count = 0
        for line in lines:
            try:
                fields = parse_fields(line)
            except ValueError as exc:
                raise ParseError(str(exc)) from None
            self.records.append(fields)
            count += 1
        return count

    def close(self):
        """Flush any trailing partial record. Returns all records."""
        if self._buffer.strip():
            try:
                fields = parse_fields(self._buffer)
            except ValueError as exc:
                raise ParseError(str(exc)) from None
            self.records.append(fields)
        self._buffer = ""
        return self.records

    @property
    def pending(self):
        """Unconsumed partial input waiting for the rest of its record."""
        return self._buffer
