#!/usr/bin/env python3
"""Offline re-verification of the preserved flagship run. No API call.

Recomputes, from the artefacts in this folder alone:
  1. the tier score (A/B/C) of out/findings.json vs corpus ground truth,
  2. an independent exact-line citation check: every non-empty quote must
     equal the corpus line at its cited file:line position.

Usage: python3 flagship/rescore.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import auditor_snapshot as auditor  # noqa: E402
import run_flagship  # noqa: E402


def main() -> int:
    corpus, stats = auditor.ingest(HERE / "corpus")
    data = json.loads((HERE / "out" / "findings.json").read_text())
    truth = json.loads(
        (HERE / "corpus" / "ground-truth.json").read_text())["findings"]
    result = run_flagship.score(data["findings"], truth, corpus)

    lines = {}
    for p in sorted((HERE / "corpus").glob("*.md")):
        lines[p.name] = p.read_text(encoding="utf-8").splitlines()
    exact = total = 0
    mismatches = []
    for f in data["findings"]:
        for side in ("a", "b"):
            quote = (f.get(f"claim_{side}") or "").strip()
            if not quote:
                continue  # dangling threads are single-sided
            total += 1
            fname, _, lineno = f[f"position_{side}"].rpartition(":L")
            cited = lines[fname][int(lineno) - 1].strip()
            if quote == cited:
                exact += 1
            else:
                mismatches.append(f[f"position_{side}"])

    print(json.dumps({
        "corpus": stats,
        "usage": data["usage"],
        "duration_s": data["duration_s"],
        "score": {k: result[k] for k in (
            "planted", "matched", "tiers", "kind_ok",
            "false_positives", "missed")},
        "citations_exact_line": f"{exact}/{total}",
        "citation_mismatches": mismatches,
    }, indent=2))
    ok = (result["matched"] == result["planted"]
          and result["false_positives"] == 0)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
