# Submission form fields — Contextmaxxing (Grand Prize)

Status: prepared, NOT submitted. Fill `<...>` placeholders at submit
time. All numbers from preserved artefacts in this repo
(`flagship/out/`, `results/`); see RESULTS.md for labelling.

- **Project title:** One-Shot Continuity Auditor
- **Category:** Grand Prize
- **Team / author:** NeuGI contributors
- **Repository URL:** https://github.com/neugi-lab/continuity-auditor
- **Demo video URL:** <video-url>
- **X post URL:** <x-post-url>

## Tagline (one line)

Reads an entire 1,176,021-token archive in one SubQ Savant request and
finds the contradictions nobody knew to search for — 40/40 planted
findings, 0 false positives, every citation verified verbatim.

## Short description (~50 words)

Continuity failures hide between statements that sit far apart in an
archive, and nobody knows in advance which pair conflicts — so
retrieval has no query to run. Our auditor sends the whole archive to
SubQ Savant in one request, gets structured findings with verbatim
evidence, and verifies every quote and position locally before
reporting.

## Long description

The One-Shot Continuity Auditor ingests a folder of documents into one
line-numbered corpus and sends it to SubQ Savant in a single request —
no chunking, no embeddings, no candidate-generation stage. The model
returns structured JSON findings in four kinds: contradiction,
superseded-decision (old decision still relied on after replacement),
dangling-thread (commitment opened, never closed), and timeline-break.
A strict taxonomy decision order in the prompt keeps kinds exact, and
healthy explicit supersessions are explicitly not findings.

Every finding is then checked by a local verification gate: schema,
verbatim quote, and exact cited position. Hallucinated evidence is
flagged, not presented. Citation quality is reported in tiers
(A exact, B position-repairable, C not verbatim) assigned by the gate,
not by model confidence.

Flagship measurement (synthetic corpus, single run, temperature 1,
model `subq-savant-latest`): 24 files, 29,871 lines, 40 planted
findings with both sides in opposite halves of the archive, plus 4
healthy supersessions. One request of 1,176,021 prompt tokens matched
40/40 findings with kind exact 40/40, 0 false positives, citation
tiers A39 B0 C1, and 74/75 citations exact at the cited line (the one
wrong agent name was caught by the gate). Supporting live runs:
15/15 at 20,181 tokens, 10/10 on a held-out paraphrased-prose archive
at 61,617 tokens, 30/30 at 140,758 tokens. We also publish the
degradation runs (32/40 at 440,903 tokens; 37/40 twice at 755,066 with
tier A 24/40 and 20/40) and a dry-run visibility bench showing no
chunk size up to 16k chars can contain very-far pairs (0/6), while
one-shot visibility is 24/24.

The repo is stdlib-only Python: one-command offline demo
(`python3 demo.py`), 17 unit tests, deterministic dataset generators
with ground truth, preserved raw artefacts for every live run, and an
offline rescore command (`python3 flagship/rescore.py`) so judges can
re-verify the flagship numbers without an API key.

## How SubQ Savant is used

The entire archive is the prompt. One `POST
https://api.subq.ai/v1/chat/completions` request carries the full
line-numbered corpus (flagship: 4,248,312 prompt chars, 1,176,021
prompt tokens) and asks for structured findings JSON. The flagship
runner streams the response and persists the raw response plus usage
before parsing. Model is configurable (`subq-savant-1.4` default in
`auditor.py`; flagship used `subq-savant-latest`), temperature is a
flag (measured runs used 1). The API key is read from the
`SUBQ_API_KEY` environment variable only.

## Why long context is essential

The conflicting pair is unknown in advance, so there is no query for
retrieval to run and no chunk boundary that is guaranteed to contain
both sides. Our dry-run ceiling bench quantifies this: pairs ≥16k
chars apart are invisible to every chunked regime tested (0/6), while
the whole-corpus window sees 24/24. The live flagship run is the same
argument at 1,176,021 tokens: both sides of all 40 pairs were in one
context, and all 40 were found.

## Usefulness

Multi-agent memory and operation logs, monorepo decision history,
multi-book continuity, compliance/policy archives — anywhere a stale
decision can hide far from its replacement. Output is an adjudicable
evidence report (both quotes, exact positions, verification badge),
not a chat answer.

## Limitations (honest)

Synthetic corpora with planted ground truth; real archives are
messier. Flagship is a single run at temperature 1 — no statistical
guarantee. Findings need human review; the gate catches invented
evidence, not wrong interpretation. Degradation at intermediate sizes
is disclosed in RESULTS.md (raw artefacts for those two sizes are not
included; flagship and supporting-run artefacts are).

## Reproduce in 60 seconds (no key)

```bash
python3 demo.py                 # offline pipeline + bench
python3 flagship/rescore.py     # re-verify flagship artefacts
python3 -m unittest discover -s tests -v
```

## Licence

MIT, Copyright (c) 2026 NeuGI contributors.
