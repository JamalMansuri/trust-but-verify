"""parsekit: a tiny incremental parser for line-oriented key=value records."""

from parsekit.parser import ParseError, Parser
from parsekit.streams import parse_stream, parse_text

__all__ = ["ParseError", "Parser", "parse_stream", "parse_text", "sniff"]
__version__ = "0.3.1"


def sniff(sample, limit=3):
    """Return up to `limit` records from the head of `sample`, or [] if the
    sample does not look like a record stream. Used for format detection."""
    parser = Parser()
    try:
        parser.feed(sample)
    except ParseError:
        return []
    return parser.records[:limit]
