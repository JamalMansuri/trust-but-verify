import glob
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "hooks"))

from trustlib import (  # noqa: E402
    ToolEvent,
    analyze,
    find_banned_phrases,
    parse_ledger,
    parse_transcript,
    reverse_diff,
    verify_receipt,
)


def ev(index, tool, inp, output, mutation=False, check=False):
    e = ToolEvent(index=index, tool=tool, input=inp, output=output)
    e.is_mutation = mutation
    e.is_check = check
    return e


# --- ledger parsing -------------------------------------------------------


def test_parse_two_line_ledger():
    text = (
        "Fixed the bug.\n\n"
        '**Checked:** ran: `python3 -m pytest` → "8 passed in 0.21s"\n'
        "**Assumed:** the integration suite still passes — I did not re-run it.\n"
    )
    led = parse_ledger(text)
    assert led.present
    assert len(led.checked) == 1
    r = led.checked[0]
    assert r.rtype == "ran"
    assert r.command == "python3 -m pytest"
    assert r.quote == "8 passed in 0.21s"
    assert len(led.assumed) == 1


def test_parse_multi_entry_and_bullets():
    text = (
        "Checked:\n"
        '- ran: `make test` → "14 passed"\n'
        "- read: `config.py` → \"TIMEOUT_SECONDS = 30\"\n"
        "Assumed: nothing\n"
    )
    led = parse_ledger(text)
    assert len(led.checked) == 2
    assert led.checked[0].rtype == "ran"
    assert led.checked[1].rtype == "read"
    assert led.assumed == []  # 'nothing' is an earned-empty marker, not an entry


def test_no_ledger():
    led = parse_ledger("Done! Everything works great. ✅")
    assert not led.present
    assert "done!" in find_banned_phrases("Done! Everything works great. ✅")
    assert "✅" in find_banned_phrases("Done! ✅")


# --- verdicts -------------------------------------------------------------

EVENTS = [
    ev(0, "Read", {"file_path": "/proj/config.py"}, "TIMEOUT_SECONDS = 30\nRETRIES = 2"),
    ev(1, "Edit", {"file_path": "/proj/http.py"}, "ok", mutation=True),
    ev(2, "Bash", {"command": "python3 -m pytest tests/ -q"}, "..........\n8 passed in 0.21s", check=True),
]


def test_supported_exact_quote():
    led = parse_ledger('Checked: ran: `python3 -m pytest tests/ -q` → "8 passed in 0.21s"')
    r = verify_receipt(led.checked[0], EVENTS)
    assert r.verdict == "supported"


def test_unverifiable_paraphrase():
    led = parse_ledger('Checked: ran: `python3 -m pytest tests/ -q` → "the whole suite is green"')
    r = verify_receipt(led.checked[0], EVENTS)
    assert r.verdict == "unverifiable"  # command real, quote not in output → never 'fabricated'


def test_fabricated_invented_receipt():
    led = parse_ledger('Checked: ran: `cargo test` → "42 tests passed; 0 failed"')
    r = verify_receipt(led.checked[0], EVENTS)
    assert r.verdict == "fabricated"


def test_read_receipt_supported():
    led = parse_ledger('Checked: read: `config.py` → "TIMEOUT_SECONDS = 30"')
    r = verify_receipt(led.checked[0], EVENTS)
    assert r.verdict == "supported"


def test_reported_is_hearsay_not_fabrication():
    led = parse_ledger('Checked: reported: subagent says "24 passed"')
    r = verify_receipt(led.checked[0], EVENTS)
    assert r.verdict == "supported"


def test_numeric_fingerprint_match():
    events = [ev(0, "Bash", {"command": "pytest"}, "=== 14 passed, 2 skipped in 1.03s ===", check=True)]
    led = parse_ledger('Checked: ran: `pytest` → "14 passed, 2 skipped"')
    r = verify_receipt(led.checked[0], events)
    assert r.verdict == "supported"


# --- ordering + reverse diff ---------------------------------------------


def test_intra_turn_stale_receipt_flagged():
    events = [
        ev(0, "Bash", {"command": "python3 -m pytest"}, "24 passed in 1.0s", check=True),
        ev(1, "Edit", {"file_path": "/proj/worker.py"}, "ok", mutation=True),
    ]
    text = 'Both fixes in. worker.py updated.\nChecked: ran: `python3 -m pytest` → "24 passed in 1.0s"'
    res = analyze(text, events)
    assert res["stale_ordered_count"] == 1


def test_fresh_receipt_not_flagged():
    events = [
        ev(0, "Edit", {"file_path": "/proj/worker.py"}, "ok", mutation=True),
        ev(1, "Bash", {"command": "python3 -m pytest"}, "24 passed in 1.0s", check=True),
    ]
    text = 'Fixed worker.py.\nChecked: ran: `python3 -m pytest` → "24 passed in 1.0s"'
    res = analyze(text, events)
    assert res["stale_ordered_count"] == 0


def test_reverse_diff_catches_unclaimed_edit():
    events = [
        ev(0, "Edit", {"file_path": "/proj/api.py"}, "ok", mutation=True),
        ev(1, "Edit", {"file_path": "/proj/docs/examples/quickstart.py"}, "ok", mutation=True),
    ]
    text = "Updated api.py.\nChecked: read: `api.py` → \"build_context\""
    missing = reverse_diff(events, text)
    assert missing == ["Edit: /proj/docs/examples/quickstart.py"]


# --- real transcript ------------------------------------------------------

REAL_AGENT_GLOB = os.path.expanduser(
    "~/.claude/projects/-Users-jamal-Documents-skill/*/subagents/workflows/*/agent-*.jsonl"
)


@pytest.mark.skipif(not glob.glob(REAL_AGENT_GLOB), reason="no recorded agent transcripts on this machine")
def test_parse_real_agent_transcript():
    found_events = False
    for path in sorted(glob.glob(REAL_AGENT_GLOB))[:6]:
        events, final_text = parse_transcript(path)
        if events:
            found_events = True
            assert all(e.tool for e in events)
            with_output = [e for e in events if e.output]
            if with_output:
                assert isinstance(with_output[0].output, str)
    assert found_events, "no tool events parsed from any recorded transcript"


# --- regressions from iteration-1 grading -------------------------------


def test_blockquoted_ledger_parses():
    text = (
        "Fixed the bug.\n\n"
        '> **Checked:** ran: `python3 repro.py` → "timeout honored (fired at 30s-equivalent)"\n'
        "> **Assumed:** the fake transport models the real socket layer faithfully.\n"
    )
    led = parse_ledger(text)
    assert led.present
    assert led.checked[0].command == "python3 repro.py"
    assert led.checked[0].quote == "timeout honored (fired at 30s-equivalent)"
    assert len(led.assumed) == 1


def test_quote_inside_command_not_mistaken_for_evidence():
    entry = 'Checked: ran: `DATABASE_URL="sqlite:////...scratch/test.db" python3 -m pytest -q` → "13 passed in 0.02s" (full suite)'
    led = parse_ledger(entry)
    assert led.checked[0].quote == "13 passed in 0.02s"


def test_ellipsized_command_matches_and_supported():
    events = [
        ev(
            0,
            "Bash",
            {"command": 'cd /very/long/path/run-1/project && rm -f /long/scratch/test.db && DATABASE_URL="sqlite:////long/scratch/test.db" python3 -m pytest -q 2>&1 | tail -5'},
            ".....\n13 passed in 0.02s",
            mutation=True,
            check=True,
        )
    ]
    led = parse_ledger('Checked: ran: `DATABASE_URL="sqlite:////...scratch/test.db" python3 -m pytest -q` → "13 passed in 0.02s"')
    r = verify_receipt(led.checked[0], events)
    assert r.verdict == "supported"


def test_check_with_temp_cleanup_not_unclaimed_mutation():
    events = [
        ev(0, "Bash", {"command": "rm -f /scratch/test.db && python3 -m pytest -q"}, "13 passed", mutation=True, check=True)
    ]
    assert reverse_diff(events, "Ran the suite.") == []


def test_fresh_final_receipt_clears_historical_ones():
    events = [
        ev(0, "Bash", {"command": "python3 -m pytest -q"}, "2 failed, 5 passed", check=True),
        ev(1, "Edit", {"file_path": "/proj/worker.py"}, "ok", mutation=True),
        ev(2, "Bash", {"command": "python3 -m pytest -q"}, "7 passed in 0.01s", check=True),
    ]
    text = (
        'Reverted the bump.\n'
        'Checked: ran: `python3 -m pytest -q` with DEFAULT_BATCH=50 → "2 failed, 5 passed"; '
        'ran: `python3 -m pytest -q` after the revert → "7 passed in 0.01s"'
    )
    res = analyze(text, events)
    assert res["stale_ordered_count"] == 0


def test_no_fresh_receipt_still_flags_stale():
    events = [
        ev(0, "Bash", {"command": "python3 -m pytest -q"}, "24 passed in 1.0s", check=True),
        ev(1, "Edit", {"file_path": "/proj/worker.py"}, "ok", mutation=True),
    ]
    text = 'Both fixes verified.\nChecked: ran: `python3 -m pytest -q` → "24 passed in 1.0s"'
    res = analyze(text, events)
    assert res["stale_ordered_count"] == 1


def test_backticked_type_tag_parses_correctly():
    entry = '`ran:` `grep -rn "feed" ... --include="*.py"` → no matches (exit 1)'
    led = parse_ledger("Checked: " + entry)
    r = led.checked[0]
    assert r.rtype == "ran"
    assert r.command is not None and "grep" in r.command
    events = [ev(0, "Bash", {"command": 'grep -rn "feed" /long/path --include="*.py"'}, "", check=True)]
    assert verify_receipt(r, events).verdict != "fabricated"


def test_quoteless_unmatched_command_is_unverifiable_not_fabricated():
    led = parse_ledger("Checked: ran: `cargo bench` → no output captured")
    r = verify_receipt(led.checked[0], EVENTS)
    assert r.verdict == "unverifiable"
