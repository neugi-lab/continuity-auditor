#!/usr/bin/env python3
"""Score findings.json against ground-truth.json: recall/precision/kind/positions.
Usage: python3 bench/score.py <findings.json> <ground-truth.json>
Match = same position pair (either order); dangling = position_a match.
"""
import json, pathlib, sys

def score(findings, truth):
    planted = truth["planted"]
    used, tp, kind_ok, pos_ok, strict_tp = set(), 0, 0, 0, 0
    for t in planted:
        for i, f in enumerate(findings):
            if i in used: continue
            pair = {str(f.get("position_a")), str(f.get("position_b"))}
            want = {t["position_a"], t.get("position_b", t["position_a"]), t.get("position_reliance", t["position_a"])}
            if pair <= want and len(pair & want) == 2 or (t["kind"] == "dangling-thread" and t["position_a"] in pair):
                used.add(i); tp += 1; pos_ok += 1
                if f.get("kind") == t["kind"]:
                    kind_ok += 1
                    if f.get("quote_verified") and f.get("position_verified", True):
                        strict_tp += 1
                break
    fp = len(findings) - len(used)
    return {"planted": len(planted), "found": tp, "recall": tp/len(planted) if planted else 0,
            "precision": tp/len(findings) if findings else 0, "false_positives": fp,
            "kind_exact": kind_ok, "position_exact": pos_ok,
            "strict_found": strict_tp, "strict_recall": strict_tp/len(planted) if planted else 0,
            "quote_verified": sum(1 for f in findings if f.get("quote_verified"))}

if __name__ == "__main__":
    f = json.loads(pathlib.Path(sys.argv[1]).read_text())
    findings = f["findings"] if isinstance(f, dict) else f
    truth = json.loads(pathlib.Path(sys.argv[2]).read_text())
    print(json.dumps(score(findings, truth), indent=2))
