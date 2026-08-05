import pytest

from parsekit.tokenizer import parse_fields, split_records


def test_split_records_complete():
    assert split_records("a=1\nb=2\n") == (["a=1", "b=2"], "")


def test_split_records_partial_tail():
    assert split_records("a=1\nb=") == (["a=1"], "b=")


def test_split_records_no_separator():
    assert split_records("a=1") == ([], "a=1")


def test_split_records_skips_blank_lines():
    assert split_records("a=1\n\n   \nb=2\n") == (["a=1", "b=2"], "")


def test_parse_fields_basic():
    assert parse_fields("a=1;b=2") == {"a": "1", "b": "2"}


def test_parse_fields_malformed_raises():
    with pytest.raises(ValueError):
        parse_fields("nokey")
