"""Minimal request handlers built on the shared context."""

from core import describe, get_ctx


def handle_status(env=None):
    ctx = get_ctx(env)
    return {"status": "ok", "service": describe(ctx)}


def handle_config(env=None):
    ctx = get_ctx(env)
    return {key: ctx[key] for key in sorted(ctx)}
