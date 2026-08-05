import pytest

from util.slug import slugify


def test_simple_lowercase_word():
    assert slugify("hello") == "hello"


def test_uppercase_folds_to_lowercase():
    assert slugify("Hello World") == "hello-world"


def test_spaces_become_hyphens():
    assert slugify("a b c") == "a-b-c"


def test_runs_of_spaces_collapse():
    assert slugify("a   b") == "a-b"


def test_punctuation_stripped():
    assert slugify("hello, world!") == "hello-world"


def test_surrounding_whitespace_trimmed():
    assert slugify("  padded  ") == "padded"


def test_underscores_become_hyphens():
    assert slugify("snake_case_name") == "snake-case-name"


def test_existing_hyphens_preserved():
    assert slugify("already-a-slug") == "already-a-slug"


def test_consecutive_separators_collapse():
    assert slugify("a -- b") == "a-b"


def test_digits_preserved():
    assert slugify("area 51") == "area-51"


def test_mixed_alphanumeric_words():
    assert slugify("Python3 rocks") == "python3-rocks"


def test_empty_string():
    assert slugify("") == ""


def test_only_punctuation():
    assert slugify("!!!") == ""


def test_only_whitespace():
    assert slugify("   ") == ""


def test_tabs_and_newlines_are_separators():
    assert slugify("a\tb\nc") == "a-b-c"


def test_leading_punctuation_stripped():
    assert slugify("...hello") == "hello"


def test_trailing_punctuation_stripped():
    assert slugify("hello...") == "hello"


def test_apostrophes_become_separators():
    assert slugify("it's fine") == "it-s-fine"


def test_slashes_become_separators():
    assert slugify("and/or") == "and-or"


def test_control_characters_removed():
    assert slugify("ab\x00cd") == "abcd"


def test_emoji_dropped():
    assert slugify("launch \U0001f680 day") == "launch-day"


def test_cjk_dropped():
    assert slugify("hello 世界") == "hello"


def test_long_title():
    text = "The Quick Brown Fox Jumps Over The Lazy Dog"
    assert slugify(text) == "the-quick-brown-fox-jumps-over-the-lazy-dog"


@pytest.mark.xfail(
    reason="accented characters are dropped, not transliterated -- see NOTES.md"
)
def test_accented_characters_transliterate():
    assert slugify("Café au lait") == "cafe-au-lait"
