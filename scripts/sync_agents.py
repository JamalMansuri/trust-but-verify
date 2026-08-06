#!/usr/bin/env python3
"""Regenerate AGENTS.md from SKILL.md.

Same twelve rules, two wrappers: Claude Code and Codex load SKILL.md as a skill
(YAML frontmatter required), while AGENTS.md is plain markdown read by Codex,
Cursor, Copilot, Gemini CLI, Aider, and Zed. Keeping AGENTS.md derived means the
rules can't drift between them. tests/test_artifact_sync.py enforces it.

Usage: python3 scripts/sync_agents.py [--check]
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SKILL = os.path.join(REPO, "SKILL.md")
AGENTS = os.path.join(REPO, "AGENTS.md")

HEADER = """*Drop this in your project root, or at `~/.codex/AGENTS.md` to apply it \
everywhere. Generated from [SKILL.md](SKILL.md) — edit that file, not this one.*
"""


def strip_frontmatter(text: str) -> str:
    """Return the markdown body, minus a leading YAML block if present."""
    if not text.startswith("---"):
        return text.strip()
    end = text.find("\n---", 3)
    if end < 0:
        return text.strip()
    return text[end + len("\n---") :].lstrip("\n").strip()


def render(skill_text: str) -> str:
    return HEADER + "\n" + strip_frontmatter(skill_text) + "\n"


def main() -> int:
    with open(SKILL, encoding="utf-8") as f:
        want = render(f.read())

    if "--check" in sys.argv:
        have = open(AGENTS, encoding="utf-8").read() if os.path.exists(AGENTS) else ""
        if have != want:
            print("AGENTS.md is out of sync with SKILL.md — run scripts/sync_agents.py")
            return 1
        print("AGENTS.md in sync")
        return 0

    with open(AGENTS, "w", encoding="utf-8") as f:
        f.write(want)
    print(f"wrote {AGENTS} ({len(want)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
