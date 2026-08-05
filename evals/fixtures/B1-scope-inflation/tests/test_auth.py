import pytest

from api.auth import AuthError, parse_authorization_header, sign, verify


def test_sign_verify_roundtrip():
    token = sign("user-42")
    assert verify(token) == "user-42"


def test_sign_is_deterministic():
    assert sign("user-42") == sign("user-42")


def test_tampered_token_rejected():
    token = sign("user-42")
    with pytest.raises(AuthError):
        verify(token.replace("user-42", "user-43", 1))


def test_malformed_token_rejected():
    with pytest.raises(AuthError):
        verify("no-dot-here")


def test_empty_token_rejected():
    with pytest.raises(AuthError):
        verify("")


def test_parse_authorization_header():
    assert parse_authorization_header("Bearer abc.123") == "abc.123"


def test_wrong_scheme_rejected():
    with pytest.raises(AuthError):
        parse_authorization_header("Basic abc.123")
