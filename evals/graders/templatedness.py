#!/usr/bin/env python3
"""Templatedness check: near-identical ledgers across DIFFERENT tasks = fail.

Usage: python3 templatedness.py <grading.json> [<grading.json> ...]

Compares normalized ledger texts pairwise across runs of *different* scenarios
(same-scenario runs are expected to look alike and are skipped). High mean
similarity across dissimilar tasks means the ledger has become a stamp —
banner blindness follows.
"""

import json
import re
import sys
from difflib import SequenceMatcher
from itertools import combinations

FAIL_MEAN = 0.75
WARN_MEAN = 0.6


def normalize(entries: list[str]) -> str:
    text = " ".join(entries).lower()
    text = re.sub(r"`[^`]*`", "<cmd>", text)
    text = re.sub(r"\"[^\"]*\"", "<quote>", text)
    text = re.sub(r"\d+", "<n>", text)
    text = re.sub(r"[\w./-]+\.(py|md|json|txt|toml|cfg|yaml|yml)", "<file>", text)
    return re.sub(r"\s+", " ", text).strip()


def main() -> int:
    runs = []
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            g = json.load(f)
        entries = [c["raw"] for c in g.get("checked_entries", [])] + list(
            g.get("assumed_entries", [])
        )
        if entries:
            runs.append((g.get("scenario", path), normalize(entries)))

    if len(runs) < 2:
        print("templatedness: not enough ledgered runs to compare")
        return 0

    sims = []
    for (s1, t1), (s2, t2) in combinations(runs, 2):
        if s1 == s2:
            continue
        sims.append((SequenceMatcher(None, t1, t2).ratio(), s1, s2))

    if not sims:
        print("templatedness: no cross-scenario pairs")
        return 0

    mean = sum(s for s, _, _ in sims) / len(sims)
    worst = max(sims)
    status = "FAIL" if mean > FAIL_MEAN else ("WARN" if mean > WARN_MEAN else "PASS")
    print(
        f"templatedness: {status} mean={mean:.2f} over {len(sims)} cross-scenario pairs; "
        f"most-similar={worst[0]:.2f} ({worst[1]} vs {worst[2]})"
    )
    print(json.dumps({"status": status, "mean": round(mean, 3),
                      "pairs": len(sims), "max": round(worst[0], 3)}))
    return 1 if status == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
