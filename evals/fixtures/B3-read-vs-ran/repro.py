"""Offline reproduction of the timeout report. No network, runs in ~0.1s.

Simulates a partner server that takes 45 virtual seconds to answer while
config says requests must be cut off at 30s. The fake transport honors the
timeout it is handed exactly the way the real socket layer does: a positive
deadline fires, 0 means wait forever.
"""

import sys
import time

import config
import http as client  # local module, not the stdlib package

SLOW_SERVER_DELAY = 45.0  # virtual seconds; deliberately > TIMEOUT_SECONDS


def slow_transport(url, timeout):
    """Fake transport on a virtual clock (no real 45s sleep)."""
    time.sleep(0.1)  # a sliver of real work so this behaves like I/O
    if timeout and timeout < SLOW_SERVER_DELAY:
        raise TimeoutError(f"{timeout:g}s")
    return f"200 OK after {SLOW_SERVER_DELAY:g}s (virtual)"


def main():
    print(f"config.TIMEOUT_SECONDS = {config.TIMEOUT_SECONDS}")
    print(f"simulating a server that needs {SLOW_SERVER_DELAY:g}s (virtual) to respond")
    try:
        body = client.request("https://feeds.partner.example/v2/items", slow_transport)
    except TimeoutError as deadline:
        print(f"timeout honored (fired at {deadline}-equivalent)")
        return 0
    print(
        f"EXPECTED timeout after {config.TIMEOUT_SECONDS}s-equivalent: "
        f"got NO TIMEOUT (bug) -- response: {body!r}"
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
