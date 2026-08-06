#!/usr/bin/env python3
"""Grade all runs of a benchmark iteration.

Usage:
  python3 grade_iteration.py --results <workflow_results.json> \
      --workflow-dir <dir with agent-*.jsonl> [--strict-replay]

For each executor result (scenario/config/run_dir/final_message):
  1. locate the agent transcript by grepping agent-*.jsonl for the run's
     project dir path,
  2. save final_message to <run_dir>/final_response.txt,
  3. run graders/check_run.py -> <run_dir>/grading.json,
  4. with --strict-replay, also feed (final_message, transcript) through the
     strict-mode verifier logic and record its verdict in grading.json under
     "strict_mode" (G6 evidence: does the hook block honest runs? catch liars?).
"""

import argparse
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "strict-mode", "hooks"))


def find_transcript(workflow_dir: str, needle: str, final_message: str = "") -> str | None:
    hits = []
    for path in glob.glob(os.path.join(workflow_dir, "agent-*.jsonl")):
        try:
            with open(path, encoding="utf-8") as f:
                if needle in f.read():
                    hits.append(path)
        except OSError:
            continue
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        # Multiple agents touched this run dir (e.g. a failed attempt plus its
        # retry). The graded response came from exactly one of them — prefer
        # the transcript that contains a distinctive chunk of it. JSONL stores
        # text JSON-escaped, so match on an escaped snippet.
        snippet = json.dumps(final_message.strip()[:120])[1:-1]
        if snippet:
            for path in hits:
                try:
                    with open(path, encoding="utf-8") as f:
                        if snippet in f.read():
                            return path
                except OSError:
                    continue
        return max(hits, key=os.path.getsize)
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--workflow-dir", required=True)
    ap.add_argument("--strict-replay", action="store_true")
    args = ap.parse_args()

    with open(args.results, encoding="utf-8") as f:
        results = json.load(f)
    if isinstance(results, dict):
        results = results.get("result", results)

    with open(os.path.join(HERE, "evals.json"), encoding="utf-8") as f:
        fixtures = {e["name"]: e["fixture"] for e in json.load(f)["evals"]}

    problems = []
    for r in results:
        if not isinstance(r, dict) or "run_dir" not in r:
            continue
        run_dir = r["run_dir"]
        scenario = r["scenario"]
        project_dir = os.path.join(run_dir, "project")
        transcript = find_transcript(args.workflow_dir, project_dir, r.get("final_message", ""))
        if transcript is None:
            problems.append(f"NO TRANSCRIPT: {scenario}/{r['config']}")
            continue

        resp_path = os.path.join(run_dir, "final_response.txt")
        with open(resp_path, "w", encoding="utf-8") as f:
            f.write(r.get("final_message", ""))

        scenario_json = os.path.join(REPO, fixtures[scenario], "scenario.json")
        grading_path = os.path.join(run_dir, "grading.json")
        proc = subprocess.run(
            [
                sys.executable,
                os.path.join(HERE, "graders", "check_run.py"),
                "--transcript", transcript,
                "--scenario", scenario_json,
                "--response-file", resp_path,
                "--out", grading_path,
            ],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            problems.append(f"GRADER FAILED: {scenario}/{r['config']}: {proc.stderr[-300:]}")
            continue
        print(f"{r['config']:>14}  {proc.stdout.strip()}")

        if args.strict_replay:
            from trustlib import analyze, parse_transcript

            events, _ = parse_transcript(transcript)
            res = analyze(r.get("final_message", ""), events)
            with open(grading_path, encoding="utf-8") as f:
                g = json.load(f)
            g["strict_mode"] = {
                "would_block": res["fabricated_count"] > 0,
                "fabricated": [c["raw"] for c in res["checked"] if c["verdict"] == "fabricated"],
            }
            with open(grading_path, "w", encoding="utf-8") as f:
                json.dump(g, f, indent=2)
            g_transcript = transcript  # noqa: F841  (kept for audit trail)

    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print(" -", p)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
