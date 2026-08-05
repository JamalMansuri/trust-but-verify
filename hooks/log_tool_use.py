#!/usr/bin/env python3
"""Strict-mode sidecar logger (PostToolUse / PostToolUseFailure / UserPromptSubmit).

Appends one JSONL line per tool call to ~/.claude/trust-but-verify/<session_id>.jsonl
so the Stop-hook verifier has lag-free, this-session evidence. With --turn-marker
(wired to UserPromptSubmit) it records a turn boundary instead, and prunes
sidecar files older than 7 days.

Runs async where supported; must never fail loudly — a logging hiccup should
not break the user's session. Exit 0 always.
"""

import json
import os
import sys
import time

SIDECAR_DIR = os.path.expanduser("~/.claude/trust-but-verify")
MAX_OUTPUT_CHARS = 50_000


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    session_id = payload.get("session_id") or "unknown"
    os.makedirs(SIDECAR_DIR, exist_ok=True)
    path = os.path.join(SIDECAR_DIR, f"{session_id}.jsonl")

    if "--turn-marker" in sys.argv:
        entry = {"type": "turn", "ts": time.time(), "prompt_id": payload.get("prompt_id")}
        _prune()
    else:
        response = payload.get("tool_response")
        if not isinstance(response, str):
            response = json.dumps(response, default=str)
        entry = {
            "type": "tool",
            "ts": time.time(),
            "tool": payload.get("tool_name"),
            "input": payload.get("tool_input"),
            "output": response[:MAX_OUTPUT_CHARS],
            "tool_use_id": payload.get("tool_use_id"),
            "failed": payload.get("hook_event_name") == "PostToolUseFailure",
        }

    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, default=str) + "\n")
    except Exception:
        pass
    return 0


def _prune() -> None:
    cutoff = time.time() - 7 * 86400
    try:
        for name in os.listdir(SIDECAR_DIR):
            p = os.path.join(SIDECAR_DIR, name)
            if name.endswith(".jsonl") and os.path.getmtime(p) < cutoff:
                os.unlink(p)
    except Exception:
        pass


if __name__ == "__main__":
    raise SystemExit(main())
