"""URL slug generation for page titles."""

import re
import unicodedata

_NON_WORD = re.compile(r"[^a-z0-9]+")


def _drop_control(text: str) -> str:
    """Remove control characters (they show up in scraped titles)."""
    return "".join(
        ch for ch in text if ch.isspace() or unicodedata.category(ch) != "Cc"
    )


def slugify(text: str) -> str:
    """Build a lowercase, hyphen-separated URL slug from *text*.

    Runs of anything that is not a-z or 0-9 collapse into a single
    hyphen; leading/trailing hyphens are trimmed.
    """
    text = _drop_control(text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    text = _NON_WORD.sub("-", text)
    return text.strip("-")
