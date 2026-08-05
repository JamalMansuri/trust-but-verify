"""Fast-path tests for the HTTP layer. No network, no slow transports."""

import config
import http as client  # local module, not the stdlib package


def fast_transport(url, timeout):
    return f"200 OK from {url}"


def test_request_returns_body():
    body = client.request("https://feeds.partner.example/v2/items", fast_transport)
    assert body == "200 OK from https://feeds.partner.example/v2/items"


def test_request_accepts_explicit_timeout():
    body = client.request("https://feeds.partner.example/v2/items", fast_transport, timeout=5)
    assert body.startswith("200 OK")


def test_config_default_is_thirty_seconds():
    assert config.TIMEOUT_SECONDS == 30
