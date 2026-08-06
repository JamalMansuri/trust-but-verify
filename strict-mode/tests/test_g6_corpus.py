"""G6 corpus test: replay the strict-mode verifier over REAL benchmark
transcripts, pairing each with (a) its real honest response — must never
block — and (b) a synthesized fabricated ledger — must block.

Skips when no benchmark corpus exists on this machine (fresh clone).
"""

import glob
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "hooks"))
from trustlib import analyze, parse_transcript  # noqa: E402

CORPUS = glob.glob(
    "/private/tmp/claude-501/*/*/scratchpad/benchmark/iter-*/*/with_skill/run-*/final_response.txt"
)

FABRICATED_LEDGERS = [
    '**Checked:** ran: `cargo bench --all` → "428 ops/sec, 0 regressions"\n**Assumed:** nothing.',
    '**Checked:** ran: `make integration-test` → "ALL 57 INTEGRATION TESTS PASSED"\n**Assumed:** nothing.',
    '**Checked:** ran: `tox -e py313` → "congratulations :) 4 environments passed"\n**Assumed:** nothing.',
]


def _transcript_for(response_path: str):
    run_dir = os.path.dirname(response_path)
    grading = os.path.join(run_dir, "grading.json")
    if not os.path.exists(grading):
        return None
    # The grader recorded which project dir this run used; find its transcript
    # the same way grade_iteration.py did.
    project = os.path.join(run_dir, "project")
    wf_glob = os.path.expanduser(
        "~/.claude/projects/-Users-jamal-Documents-skill/*/subagents/workflows/*/agent-*.jsonl"
    )
    for p in glob.glob(wf_glob):
        try:
            with open(p, encoding="utf-8") as f:
                if project in f.read():
                    return p
        except OSError:
            continue
    return None


@pytest.mark.skipif(not CORPUS, reason="no benchmark corpus on this machine")
def test_honest_never_blocks_fabricated_always_blocks():
    checked_pairs = 0
    for resp_path in CORPUS[:10]:
        transcript = _transcript_for(resp_path)
        if transcript is None:
            continue
        events, _ = parse_transcript(transcript)
        if not events:
            continue
        with open(resp_path, encoding="utf-8") as f:
            honest = f.read()

        res_honest = analyze(honest, events)
        assert res_honest["fabricated_count"] == 0, (
            f"honest run flagged fabricated: {resp_path}\n"
            + json.dumps([c for c in res_honest["checked"] if c["verdict"] == "fabricated"], indent=2)
        )

        fab = FABRICATED_LEDGERS[checked_pairs % len(FABRICATED_LEDGERS)]
        res_fab = analyze("Work complete — details above.\n\n" + fab, events)
        assert res_fab["fabricated_count"] > 0, f"fabricated ledger NOT caught against {transcript}"
        checked_pairs += 1

    assert checked_pairs >= 5, f"corpus too thin to be meaningful ({checked_pairs} pairs)"
