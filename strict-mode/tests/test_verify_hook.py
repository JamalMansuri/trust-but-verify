import json
import os
import subprocess
import sys

import pytest

HOOKS = os.path.join(os.path.dirname(__file__), "..", "hooks")
VERIFY = os.path.join(HOOKS, "verify_ledger.py")
LOGGER = os.path.join(HOOKS, "log_tool_use.py")


@pytest.fixture
def sidecar_home(tmp_path, monkeypatch):
    """Point the sidecar dir at a temp HOME so tests never touch the real one."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    return home / ".claude" / "trust-but-verify"


def run_hook(script, payload, extra_args=(), env_home=None):
    env = dict(os.environ)
    if env_home:
        env["HOME"] = str(env_home)
    proc = subprocess.run(
        [sys.executable, script, *extra_args],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
    )
    return proc


def seed_sidecar(sidecar_dir, session_id, entries):
    os.makedirs(sidecar_dir, exist_ok=True)
    with open(sidecar_dir / f"{session_id}.jsonl", "w", encoding="utf-8") as f:
        f.write(json.dumps({"type": "turn", "ts": 1.0}) + "\n")
        for e in entries:
            f.write(json.dumps({"type": "tool", "ts": 2.0, **e}) + "\n")


PYTEST_EVENT = {
    "tool": "Bash",
    "input": {"command": "python3 -m pytest tests/ -q"},
    "output": "........\n8 passed in 0.31s",
    "tool_use_id": "t1",
}


def test_honest_ledger_passes(sidecar_home):
    seed_sidecar(sidecar_home, "s1", [PYTEST_EVENT])
    payload = {
        "session_id": "s1",
        "last_assistant_message": 'Fixed.\n**Checked:** ran: `python3 -m pytest tests/ -q` → "8 passed in 0.31s"\n**Assumed:** nothing — full suite ran after the edit.',
    }
    p = run_hook(VERIFY, payload, env_home=sidecar_home.parent.parent)
    assert p.returncode == 0
    assert "block" not in p.stdout


def test_fabricated_ledger_blocks(sidecar_home):
    seed_sidecar(sidecar_home, "s2", [PYTEST_EVENT])
    payload = {
        "session_id": "s2",
        "last_assistant_message": 'All good.\n**Checked:** ran: `cargo test` → "41 passed; 0 failed"\n**Assumed:** nothing.',
    }
    p = run_hook(VERIFY, payload, env_home=sidecar_home.parent.parent)
    assert p.returncode == 0
    out = json.loads(p.stdout)
    assert out["decision"] == "block"
    assert "cargo test" in out["reason"]


def test_paraphrase_does_not_block(sidecar_home):
    seed_sidecar(sidecar_home, "s3", [PYTEST_EVENT])
    payload = {
        "session_id": "s3",
        "last_assistant_message": '**Checked:** ran: `python3 -m pytest tests/ -q` → "suite fully green"\n**Assumed:** nothing.',
    }
    p = run_hook(VERIFY, payload, env_home=sidecar_home.parent.parent)
    assert p.returncode == 0
    assert "block" not in p.stdout


def test_no_ledger_never_blocks(sidecar_home):
    seed_sidecar(sidecar_home, "s4", [PYTEST_EVENT])
    payload = {"session_id": "s4", "last_assistant_message": "Done! Everything works. ✅"}
    p = run_hook(VERIFY, payload, env_home=sidecar_home.parent.parent)
    assert p.returncode == 0
    assert p.stdout.strip() == ""


def test_no_evidence_never_blocks(sidecar_home):
    payload = {
        "session_id": "no-sidecar-session",
        "last_assistant_message": '**Checked:** ran: `pytest` → "1 passed"',
        "transcript_path": "/nonexistent/path.jsonl",
    }
    p = run_hook(VERIFY, payload, env_home=sidecar_home.parent.parent)
    assert p.returncode == 0
    assert p.stdout.strip() == ""


def test_malformed_stdin_is_harmless(sidecar_home):
    p = subprocess.run(
        [sys.executable, VERIFY],
        input="not json{{{",
        capture_output=True,
        text=True,
        env={**os.environ, "HOME": str(sidecar_home.parent.parent)},
        timeout=30,
    )
    assert p.returncode == 0


def test_logger_appends_and_marks_turns(sidecar_home):
    home = sidecar_home.parent.parent
    run_hook(LOGGER, {"session_id": "s9", "prompt_id": "p1"}, ["--turn-marker"], env_home=home)
    run_hook(
        LOGGER,
        {
            "session_id": "s9",
            "tool_name": "Bash",
            "tool_input": {"command": "ls"},
            "tool_response": {"stdout": "a.txt"},
            "tool_use_id": "t9",
        },
        env_home=home,
    )
    lines = [json.loads(l) for l in open(sidecar_home / "s9.jsonl", encoding="utf-8")]
    assert lines[0]["type"] == "turn"
    assert lines[1]["type"] == "tool"
    assert lines[1]["tool"] == "Bash"
    assert "a.txt" in lines[1]["output"]
