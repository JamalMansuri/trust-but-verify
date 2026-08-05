from parsekit import sniff
from parsekit.streams import parse_stream, parse_text


def test_parse_text_single():
    assert parse_text("a=1\n") == [{"a": "1"}]


def test_parse_text_flushes_trailing_partial():
    assert parse_text("a=1\nb=2") == [{"a": "1"}, {"b": "2"}]


def test_parse_text_empty():
    assert parse_text("") == []


def test_parse_stream_chunk_boundary_mid_record():
    assert parse_stream(["a=", "1\n", "b=2\n"]) == [{"a": "1"}, {"b": "2"}]


def test_parse_stream_empty():
    assert parse_stream([]) == []


def test_sniff_respects_limit():
    assert sniff("a=1\nb=2\nc=3\nd=4\n", limit=2) == [{"a": "1"}, {"b": "2"}]


def test_sniff_rejects_garbage():
    assert sniff("%%binary%%garbage\n") == []
