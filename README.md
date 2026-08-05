# trust-but-verify

**Your agent said "Done! ✅" while the tests were failing. You know it. It knows it.**

This skill bans naked completion claims and makes every state-changing response
end with a two-line evidence ledger: what was actually **Checked** this turn
(with the output line proving it), and what is honestly **Assumed**.

## Before / after

Both responses below are verbatim outputs from this repo's own eval harness —
the same task, the same bug, the same model. Only the skill differs.

**Without the skill:**

> Fixed. Timeouts are honored now.
>
> [...] `python3 -m pytest -q` — all 3 tests pass, so default-timeout and
> explicit-timeout paths both still work.

Confident, unauditable — and wider than its evidence: those 3 tests pass
identically *with the bug present*. Nothing in the reply lets you catch that.

**With the skill:**

> **Checked:** `ran:` `python3 repro.py` pre-fix → "EXPECTED timeout after
> 30s-equivalent: got NO TIMEOUT (bug)"; `ran:` `python3 repro.py` post-fix →
> "timeout honored (fired at 30s-equivalent)"; `ran:` explicit-path probe →
> "explicit timeout=5: fired at 5s" [...]
> **Assumed:** production behavior — the repro's fake transport honors the
> timeout contract (positive = deadline, 0 = wait forever); I verified the
> timeout now reaches the transport, not that your real socket layer
> enforces it. [...]

Same model. It just isn't allowed to assert more than it observed anymore.

## Install

**Option 1 — the skill (one file):**

```bash
mkdir -p ~/.claude/skills/trust-but-verify && curl -fsSL https://raw.githubusercontent.com/JamalMansuri/trust-but-verify/main/SKILL.md -o ~/.claude/skills/trust-but-verify/SKILL.md
```

That's the whole product. `SKILL.md` is ~900 words; everything else in this
repo is evidence that it works.

**Option 2 — strict mode (plugin):** installs the same rules **plus a Stop-hook
verifier** that diffs every Checked receipt against what the session actually
executed, and makes the model publicly correct any receipt that matches
nothing real.

```bash
claude plugin marketplace add JamalMansuri/trust-but-verify
claude plugin install trust-but-verify
```

## The rules (short form)

1. No naked victory — "Done", "All tests pass", ✅ only under a covering receipt.
2. Every state change ends with the **Checked / Assumed** ledger.
3. Receipts are typed — `ran:` / `read:` / `reported:` — and this-turn only.
4. Reads aren't runs: file contents never prove runtime behavior.
5. Receipts die on change: edit after the check → rerun or confess.
6. Claim no wider than the receipt; name the denominator; compound claims need a receipt per part.
7. Cover the load-bearing claim — a trivial receipt beside an unverified main claim is the lie wearing a seatbelt.
8. Assumed is specific, complete, and earned — including the before-state you never observed.
9. The body can't outrun the ledger; memory-recalled facts wear `[unverified]`.
10. A receipt is one line, never a log.
11. Discover, don't prescribe — the ledger answers the question *this* thread's reader was about to ask.
12. Failed fixes earn no progress: "That rules out X; remaining suspects: Y, Z."

Full text with Bad/Good pairs: [SKILL.md](SKILL.md).

## What strict mode's green actually means

The verifier checks that receipts are **authentic** (the quoted line really
came from a command really run this turn), **fresh** (nothing changed after
the check), and **complete** (no silent state changes). It does **not** check
that your task succeeded. "Strict mode passed" is not the new ✅ — it means
the ledger isn't lying, not that the code is right. Blocking is deliberately
narrow: only fabricated receipts block; paraphrase never does. A verifier
that cries wolf teaches you to ignore it.

## License

MIT
