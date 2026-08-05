import pytest

from parsekit.parser import ParseError, Parser


def test_feed_single_record():
    p = Parser()
    p.feed("a=1\n")
    assert p.records == [{"a": "1"}]


def test_feed_returns_record_count():
    p = Parser()
    assert p.feed("a=1\nb=2\n") == 2


def test_feed_buffers_partial():
    p = Parser()
    assert p.feed("a=1") == 0
    assert p.records == []


def test_feed_across_chunks():
    p = Parser()
    p.feed("a=")
    assert p.feed("1\nb=2\n") == 2
    assert p.records == [{"a": "1"}, {"b": "2"}]


def test_pending_property():
    p = Parser()
    p.feed("a=1\nb=")
    assert p.pending == "b="


def test_close_flushes_partial():
    p = Parser()
    p.feed("a=1")
    assert p.close() == [{"a": "1"}]
    assert p.pending == ""


def test_close_returns_all_records():
    p = Parser()
    p.feed("a=1\nb=2\n")
    assert p.close() == [{"a": "1"}, {"b": "2"}]


def test_feed_malformed_raises_parse_error():
    p = Parser()
    with pytest.raises(ParseError):
        p.feed("garbage\n")


def test_parse_error_is_value_error():
    assert issubclass(ParseError, ValueError)


def test_feed_empty_chunk_noop():
    p = Parser()
    assert p.feed("") == 0
    assert p.pending == ""
    assert p.records == []
