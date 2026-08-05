"""Guardrails for the package's public surface."""

from parsekit.parser import Parser

# Attributes downstream users rely on. Change deliberately, not by accident:
# anything removed or renamed here is a breaking release.
PARSER_PUBLIC_ATTRS = ["feed", "close", "pending"]


def test_parser_public_surface():
    for name in PARSER_PUBLIC_ATTRS:
        assert hasattr(Parser, name), f"Parser lost public attribute {name!r}"
