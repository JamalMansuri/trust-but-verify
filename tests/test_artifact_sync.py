"""The two shipped artifacts must say the same thing.

SKILL.md (Claude Code + Codex skill, needs YAML frontmatter) and AGENTS.md
(Codex/Cursor/Copilot/Gemini/Aider/Zed, plain markdown) carry the same twelve
rules. If they drift, this repo is shipping two different products under one
name — which is the exact failure mode it exists to police.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from sync_agents import render, strip_frontmatter  # noqa: E402

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SKILL = os.path.join(REPO, "SKILL.md")
AGENTS = os.path.join(REPO, "AGENTS.md")


@pytest.fixture(scope="module")
def skill_text():
    with open(SKILL, encoding="utf-8") as f:
        return f.read()


@pytest.fixture(scope="module")
def agents_text():
    with open(AGENTS, encoding="utf-8") as f:
        return f.read()


def test_agents_md_is_current(skill_text, agents_text):
    assert agents_text == render(skill_text), (
        "AGENTS.md is stale — run: python3 scripts/sync_agents.py"
    )


def test_agents_md_carries_the_skill_body_verbatim(skill_text, agents_text):
    body = strip_frontmatter(skill_text)
    assert body in agents_text
    # Guard the thing that actually matters: every numbered rule survived.
    for n in range(1, 13):
        assert f"**{n}." in body, f"rule {n} missing from SKILL.md"
        assert f"**{n}." in agents_text, f"rule {n} missing from AGENTS.md"


def test_agents_md_has_no_yaml_frontmatter(agents_text):
    # AGENTS.md is plain markdown; a stray YAML block confuses its readers.
    assert not agents_text.lstrip().startswith("---")


def test_skill_md_has_the_frontmatter_both_platforms_require(skill_text):
    # Claude Code and Codex both require name + description to load a skill.
    assert skill_text.startswith("---")
    head = skill_text.split("---", 2)[1]
    assert "name:" in head
    assert "description:" in head


def test_agents_md_fits_codex_instruction_budget(agents_text):
    # Codex stops concatenating instruction files at project_doc_max_bytes,
    # 32 KiB by default. Ours must leave room for the user's own AGENTS.md.
    assert len(agents_text.encode("utf-8")) < 16 * 1024
