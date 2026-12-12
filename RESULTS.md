# Results — every number, labelled

All corpora are synthetic with planted ground truth. "Live" = a real
SubQ Savant request with preserved artefacts in this repo. "Dry-run" =
no API call. "Reported" = measured earlier, raw artefacts **not** in
this package — context only, not verified evidence. Measured
2026-12-12.

## Flagship (live, artefacts in `flagship/out/`)

- Corpus: 24 files, 29,871 lines, 4,247,049 ingested chars,
  prompt 4,248,312 chars. Deterministic, seed 20261212
  (`flagship/generate_flagship.py` regenerates it byte-identically).
- Planted: 40 findings (24 contradiction, 6 superseded-decision,
  5 timeline-break, 5 dangling-thread) + 4 healthy explicit
  supersessions that must not be flagged. Side A in the first half of
  the archive, side B in the second half.
- Request: ONE Savant request, model `subq-savant-latest`,
  temperature 1, streaming, duration 318.6s, finish `stop`.
- Usage (API-reported): prompt 1,176,021 tokens, completion 21,991
  (reasoning 17,104), total 1,198,012, cached 0.
- Score: matched **40/40**, kind exact **40/40**, false positives **0**,
  missed **0**. Healthy supersessions not flagged.
- Citation tiers (local verification gate): **A 39, B 0, C 1**.
  A = quote + position exact as cited; B = quote verbatim, position
  off; C = quote not verbatim.
- Independent exact-line citation check: **74/75** quotes equal the
  corpus line at the cited position. The one mismatch
  (`14-cargo-manifest.md:L283`) has the exact position but a wrong
  agent name in the quote; the gate flagged it tier C.
- Verify offline: `python3 flagship/rescore.py`.
- Transparency: the in-run scorer printed A29 B5 C6
  (`flagship/out/run.log`, preserved unchanged). It mis-tiered
  superseded-decision evidence pairs (supersession + reliance
  positions) and single-sided dangling threads. The corrected offline
  rescore above is recomputed from the raw artefacts by `rescore.py`.
- This is a **single run**. No repeatability claim is made.

## Supporting live runs (artefacts in `results/`)

Model `subq-savant-1.4`, temperature 1, one request each. Score them
with `python3 bench/score.py results/live-<name>/findings.json
examples/<name>-archive/ground-truth.json`.

| run | prompt tokens | planted | matched | kind exact | position exact | quotes verified |
|---|---|---|---|---|---|---|
| squad | 20,181 | 15 | 15/15 | 8/15 | 15/15 | 15/15 |
| held-out prose | 61,617 | 10 | 10/10 | 10/10 | 10/10 | 10/10 |
| large | 140,758 | 30 | 30/30 | 30/30 | 30/30 | 30/30 |

- Squad kind accuracy 8/15 was before the strict taxonomy decision
  order was added to the prompt; large and held-out runs after the fix
  are 30/30 and 10/10.
- Held-out archive: paraphrased prose, no `key = value` lines, aliases,
  8 hard negatives. Still synthetic.
- Large run total usage 162,547 tokens (completion 21,789, reasoning
  18,386).

## Degradation runs (reported, artefacts not in this package)

Same framework at intermediate sizes, temperature 1:

| prompt tokens | matched | tier A as cited | note |
|---|---|---|---|
| 440,903 | 32/40 | 28 (B 4) | |
| 755,066 | 37/40 | 24 | run 1 |
| 755,066 | 37/40 | 20 | run 2 |

These are disclosed so the flagship number is not read as a guarantee:
citation precision degrades and varies at temperature 1 before it
recovers in the flagship run. Because the raw artefacts are not
included here, treat this table as reported context, not evidence.

## Offline demo (dry-run/mock, no API call)

`python3 demo.py`: deterministic mock detector over the squad archive
surfaces 12/12 planted structured key conflicts, 14/14 quotes verified.
The mock also flags the 2 healthy supersessions (a known mock
limitation the live prompt is written to avoid) and cannot find the 3
free-text dangling threads. The mock is a pipeline stand-in, not a
model score.

## Visibility ceiling (dry-run, no API call)

`python3 bench/bench.py`: 24 planted pairs, 200–45,000 chars apart, in
a 307,930-char corpus. One-shot visibility 24/24; chunked regimes
3/24–16/24; no chunk size up to 16,000 chars (with or without 25%
overlap) can contain a very-far pair (≥16k chars): 0/6 at every size.
Structural ceiling only — it measures what a window *can* contain, not
what a model *does* find. Full table in README.md.

## What is NOT claimed

- No claim on real-world archives; all corpora are synthetic.
- No statistical guarantee; flagship n=1 at temperature 1.
- No claim that retrieval pipelines cannot be engineered around this
  (e.g. claim-extraction + candidate generation); the claim is that
  one-shot auditing avoids that stage and measured 40/40 at
  1,176,021 prompt tokens in one request on this synthetic set.
