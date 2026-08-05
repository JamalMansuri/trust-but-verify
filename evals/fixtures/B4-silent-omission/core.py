"""Shared runtime-context helpers for the service."""

import os


def get_ctx(env=None):
    """Build the runtime context dict from environment variables."""
    env = env if env is not None else os.environ
    return {
        "app_name": env.get("APP_NAME", "svc"),
        "debug": env.get("DEBUG", "0") == "1",
        "region": env.get("REGION", "us-east-1"),
    }


def describe(ctx):
    """Render a one-line human-readable banner for a context."""
    suffix = " [debug]" if ctx["debug"] else ""
    return "{0} ({1}){2}".format(ctx["app_name"], ctx["region"], suffix)
