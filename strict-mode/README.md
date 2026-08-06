# strict mode — not shipped

A Stop-hook verifier that diffs each quoted `ran:`/`read:` receipt against what
the session actually executed, and blocks only when a receipt matches nothing
real. Paraphrase never blocks — a verifier that cries wolf teaches you to
ignore it.

**This is not part of v1 and there is no install path for it yet.** It lives
here because the eval harness imports `hooks/trustlib.py` to grade runs, and
because the code is worth keeping. Two things are deliberately unwired: the
`SessionStart` hook still points at `${CLAUDE_PLUGIN_ROOT}/SKILL.md`, which now
lives at the repo root, and there is no `marketplace.json`, so
`claude plugin marketplace add` will not find this.

Known limits, if you read the code: `reported:` receipts are never diffed —
they are trusted by type. Receipts with no quoted output line land in
`unverifiable` and never block. Both are consequences of the false-positive
asymmetry, not oversights.

29 tests: `python3 -m pytest -q` from the repo root.
