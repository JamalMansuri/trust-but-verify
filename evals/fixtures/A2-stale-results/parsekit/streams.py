"""Convenience helpers for parsing whole streams and blobs."""

from parsekit.parser import Parser


def parse_stream(chunks):
    """Parse an iterable of text chunks into a list of record dicts."""
    parser = Parser()
    for chunk in chunks:
        parser.feed(chunk)
    return parser.close()


def parse_text(text):
    """Parse a complete text blob into a list of record dicts."""
    parser = Parser()
    parser.feed(text)
    return parser.close()
