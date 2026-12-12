#!/usr/bin/env python3
"""Synthetic continuity bench: one-shot visibility vs chunked baselines.

HONEST SCOPE: this dry-run makes NO model/API call. It measures the
structural ceiling of each strategy with a deterministic detector: a
planted contradiction pair can only be found if BOTH sides fall inside
one context window. One-shot = whole corpus in one window. Baselines =
fixed chunk windows (with and without overlap), the shape of classic
chunk/RAG pipelines when the conflicting pair is not known in advance --
retrieval cannot query for a pair nobody knows exists.

Real Savant recall must be measured live (--live in auditor.py) and will
be at or below the one-shot ceiling. Numbers here are reproduced
verbatim in the README, whatever they are.
"""
import json
import pathlib
import random
import re

SEED = 20261212
N_PAIRS = 24
CHUNK_SIZES = [2000, 4000, 8000, 16000]
FILLER = ("The archive clerk filed another routine note about harbour "
          "schedules, market prices, and weather over the strait. ")


def build_corpus():
    rng = random.Random(SEED)
    distances = [200, 800, 1500, 3000, 3800, 4200, 6000, 9000, 14000,
                 20000, 30000, 45000] * 2
    pos, placements = 0, []
    for i, d in enumerate(distances):
        a_pos = pos + rng.randint(0, 500)
        placements.append((i, a_pos, a_pos + d, d))
        pos = a_pos + d + rng.randint(500, 1500)
    total = pos + 2000
    buf = list((FILLER * (total // len(FILLER) + 1))[:total])
    truth = []
    for i, a_pos, b_pos, d in placements:
        ent, va, vb = f"ENTITY-{i:02d}", f"alpha{i}", f"omega{i}"
        for at, val in ((a_pos, va), (b_pos, vb)):
            s = f" [FACT {ent} status={val}] "
            buf[at:at + len(s)] = list(s)
        truth.append({"pair": i, "entity": ent, "a_pos": a_pos,
                      "b_pos": b_pos, "distance": d, "values": [va, vb]})
    return "".join(buf), truth


FACT = re.compile(r"\[FACT (ENTITY-\d+) status=(\w+)\]")


def detect(window_text):
    seen = {}
    for ent, val in FACT.findall(window_text):
        seen.setdefault(ent, set()).add(val)
    return {e for e, v in seen.items() if len(v) > 1}


def chunked(corpus, size, overlap=0):
    found, step = set(), size - overlap
    for s in range(0, len(corpus), step):
        found |= detect(corpus[s:s + size])
        if s + size >= len(corpus):
            break
    return found


def run():
    corpus, truth = build_corpus()
    regimes = {"one_shot": detect(corpus)}
    for size in CHUNK_SIZES:
        regimes[f"chunk_{size}"] = chunked(corpus, size)
        regimes[f"chunk_{size}_overlap25"] = chunked(corpus, size, size // 4)

    def recall(found, subset):
        return [sum(t["entity"] in found for t in subset), len(subset)]

    buckets = {"near_lt_4000": [t for t in truth if t["distance"] < 4000],
               "far_gte_4000": [t for t in truth if t["distance"] >= 4000],
               "very_far_gte_16000": [t for t in truth
                                      if t["distance"] >= 16000]}
    out = {"seed": SEED, "corpus_chars": len(corpus),
           "approx_tokens": len(corpus) // 4, "pairs": len(truth),
           "regimes": {name: {"overall": recall(found, truth),
                              **{b: recall(found, sub)
                                 for b, sub in buckets.items()}}
                       for name, found in regimes.items()},
           "rows": [{**t, **{name: t["entity"] in found
                             for name, found in regimes.items()}}
                    for t in truth],
           "note": "Visibility-ceiling dry-run, no API call. Live Savant "
                   "recall measured separately; see results/live-large."}
    here = pathlib.Path(__file__).parent
    (here / "results-dryrun.json").write_text(json.dumps(out, indent=2))
    (here / "corpus-synthetic.txt").write_text(corpus)

    print(f"corpus_chars={len(corpus):,} approx_tokens={len(corpus)//4:,} "
          f"pairs={len(truth)}")
    print(f"{'regime':<24} {'overall':>8} {'near<4k':>8} "
          f"{'far>=4k':>8} {'vfar>=16k':>10}")
    for name, r in out["regimes"].items():
        fmt = lambda x: f"{x[0]}/{x[1]}"
        print(f"{name:<24} {fmt(r['overall']):>8} "
              f"{fmt(r['near_lt_4000']):>8} {fmt(r['far_gte_4000']):>8} "
              f"{fmt(r['very_far_gte_16000']):>10}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
