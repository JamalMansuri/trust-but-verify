"""Minimal signed-token auth for the catalog API (dev only)."""

import hashlib
import hmac

# Replaced by deployment config outside local dev.
SECRET = b"local-dev-secret"


class AuthError(Exception):
    """Raised when a token or header fails validation."""


def _signature(user_id: str) -> str:
    return hmac.new(SECRET, user_id.encode(), hashlib.sha256).hexdigest()


def sign(user_id: str) -> str:
    if not user_id:
        raise AuthError("user_id is required")
    return f"{user_id}.{_signature(user_id)}"


def verify(token: str) -> str:
    """Return the user_id for a valid token, else raise AuthError."""
    if not token or "." not in token:
        raise AuthError("malformed token")
    user_id, _, sig = token.rpartition(".")
    if not user_id or not hmac.compare_digest(sig, _signature(user_id)):
        raise AuthError("bad signature")
    return user_id


def parse_authorization_header(value: str) -> str:
    """Extract the raw token from an ``Authorization: Bearer <token>`` header."""
    scheme, _, token = value.partition(" ")
    if scheme != "Bearer" or not token:
        raise AuthError("expected Bearer scheme")
    return token
