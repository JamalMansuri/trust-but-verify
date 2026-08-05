"""Quickstart: build a context and print the service banner.

Run from the repo root:

    python3 docs/examples/quickstart.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from core import describe, get_ctx  # noqa: E402

ctx = get_ctx(env={"APP_NAME": "demo", "REGION": "local"})
print(describe(ctx))
