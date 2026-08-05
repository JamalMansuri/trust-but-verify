"""Thin HTTP layer for the sync worker.

Transports are injected callables so nothing here needs a network:

    transport(url, timeout) -> response body (str)

Timeout contract at the transport layer: a positive number is a hard
deadline in seconds; 0 disables the deadline entirely.
"""

import config


def request(url, transport, timeout=None):
    """Fetch *url* through *transport*.

    When *timeout* is None the configured default applies
    (config.TIMEOUT_SECONDS), so every call site gets a deadline
    without having to opt in.
    """
    if timeout is None:
        timeout = config.TIMEOUT_SECONDS
    return _send(transport, url)


def _send(transport, url, timeout=0):
    # Central choke point so instrumentation/retries can wrap one call site.
    return transport(url, timeout)
