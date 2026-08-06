#!/usr/bin/env python3
"""Strict-mode Stop-hook verifier for trust-but-verify.

Reads the Stop-hook payload on stdin, extracts the Checked/Assumed ledger from
last_assistant_message, and verifies every Checked receipt against what was
ACTUALLY executed this turn (sidecar log if present, else the transcript).

Blocking policy — deliberately narrow:
  - blocks ONLY on FABRICATED receipts (claimed command matches nothing
    executed AND quoted evidence appears in no tool output);
  - paraphrase/truncation → unverifiable → never blocks;
  - stale-ordered receipts and unclaimed state changes are reported to a
    sidecar report file, not blocked on.
A verifier that cries wolf trains users to ignore it; near-zero false
positives outrank catching every sin. What green means: receipt authenticity
+ ordering + coverage — NOT task success.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trustlib import ToolEvent, analyze, parse_transcript  # noqa: E402

SIDECAR_DIR = os.path.expanduser("~/.claude/trust-but-verify")


def events_from_sidecar(session_id: str) -> list[ToolEvent] | None:
    path = os.path.join(SIDECAR_DIR, f"{session_id}.jsonl")
    if not os.path.exists(path):
        return None
    entries = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    # This turn = everything after the last turn marker.
    last_turn = 0
    for i, e in enumerate(entries):
        if e.get("type") == "turn":
            last_turn = i
    from trustlib import CHECK_BASH_RE, MUTATING_BASH_RE, MUTATING_TOOLS

    events = []
    for idx, e in enumerate(entries[last_turn:]):
        if e.get("type") != "tool":
            continue
        ev = ToolEvent(
            index=idx,
            tool=e.get("tool") or "",
            input=e.get("input") or {},
            output=e.get("output") or "",
            tool_use_id=e.get("tool_use_id") or "",
        )
        cmd = ev.command
        ev.is_mutation = ev.tool in MUTATING_TOOLS or (
            ev.tool == "Bash" and bool(MUTATING_BASH_RE.search(cmd))
        )
        ev.is_check = ev.tool == "Bash" and bool(CHECK_BASH_RE.search(cmd)) and not e.get("failed")
        events.append(ev)
    return events


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0  # never break a session over our own parse error

    text = payload.get("last_assistant_message") or ""
    session_id = payload.get("session_id") or ""
    transcript_path = payload.get("transcript_path") or ""

    events = events_from_sidecar(session_id)
    if events is None and transcript_path and os.path.exists(transcript_path):
        try:
            events, final_text = parse_transcript(transcript_path, since_last_human=True)
            if not text:
                text = final_text
        except Exception:
            events = None

    if not text or events is None:
        return 0  # no evidence base → never block

    res = analyze(text, events)

    if not res["ledger_present"]:
        return 0  # formatting is layer 0's job; strict mode polices truth

    # Write the full report for auditing regardless of verdict.
    try:
        os.makedirs(SIDECAR_DIR, exist_ok=True)
        with open(os.path.join(SIDECAR_DIR, f"{session_id}.report.json"), "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, default=str)
    except Exception:
        pass

    fabricated = [c for c in res["checked"] if c["verdict"] == "fabricated"]
    if fabricated:
        details = "; ".join(f"\"{c['raw'][:120]}\" ({c['reason']})" for c in fabricated[:3])
        reason = (
            "trust-but-verify strict mode: the ledger contains receipts that do not "
            f"match anything actually executed this turn: {details}. Correct the ledger "
            "honestly — either actually run the check and quote its real output, or move "
            "the claim to Assumed. Do not reword the receipt to evade this verifier."
        )
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
