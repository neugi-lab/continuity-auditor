# One-Shot Continuity Auditor

![Continuity Auditor](docs/assets/hero.png)


[![CI](https://github.com/neugi-lab/continuity-auditor/actions/workflows/ci.yml/badge.svg)](https://github.com/neugi-lab/continuity-auditor/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-black.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-black.svg)](https://www.python.org/)
[![SubQ Savant](https://img.shields.io/badge/SubQ-Savant-black.svg)](https://subq.ai/contextmax)
[![Long context](https://img.shields.io/badge/long%20context-1%2C176%2C021%20tokens%20%C2%B7%2040%2F40-black.svg)](#)

[![Demo video poster](docs/demo-poster.jpg)](demo.mp4)

**[Watch the demo video](demo.mp4)** · [NeuGI](https://neugi.com) · Built for the [SubQ Contextmaxxing](https://subq.ai/contextmax) contest

> **Requirements:** Python 3.10+, standard library only for the offline demo and tests. No install step. A SubQ API key is needed only for a live run on your own corpus, and it is read from the environment, never stored in this repo.


**1,176,021 tokens. One request. 40/40 hidden continuity findings matched,
0 false positives.**

Feed the whole archive to SubQ Savant in a single request and catch the
contradictions nobody knew to search for. Built for the Subquadratic
*Contextmaxxing* contest; the core long-context work is done by
**SubQ Savant** in one request, no chunking, no embeddings, no RAG,
no candidate-generation stage.

> Honest scope up front: every corpus in this repo is synthetic with
> planted ground truth, and the flagship number is a **single run at
> temperature 1**. Full numbers, degradation curve, and limitations are
> in [RESULTS.md](RESULTS.md). Raw artefacts are preserved so you can
> re-score everything offline.

## The problem only long context solves

Continuity auditing over a huge corpus, a multi-book saga, months of
multi-agent operation logs, a monorepo plus its decision history. The
failures are contradictions, superseded decisions still stated as
current, dangling commitments, and timeline breaks.

The two sides of a conflict can sit in opposite halves of the archive,
and, crucially, **nobody knows in advance which pair to look for**.
Query-first retrieval has no natural query for a pair it does not know
exists. Claim-extraction pipelines can work around this with a separate
candidate-generation stage; one-shot auditing avoids that stage and lets
the model compare both sides inside one context.

## Try it in one command (offline, no key)

```bash
python3 demo.py
```

Stdlib only, no dependencies, no API call. It regenerates the synthetic
squad archive, runs the full pipeline with a deterministic offline mock
detector (a pipeline stand-in, **not** a model and not a Savant score),
scores it against ground truth (12/12 planted key conflicts surfaced),
and prints the visibility-ceiling bench. Report lands in `out/report.html`.

Verify the flagship artefacts offline, also one command:

```bash
python3 flagship/rescore.py
# matched 40/40, tiers A39 B0 C1, kind 40/40, FP 0, citations exact 74/75
```

Run the tests:

```bash
python3 -m unittest discover -s tests -v   # 17 tests, stdlib only
```

## How it uses SubQ Savant

`auditor.py` ingests a folder of `.md`/`.txt` into **one** line-numbered
document and sends the entire corpus in **one Savant request** via the
SubQ API (`https://api.subq.ai/v1/chat/completions`, model configurable,
default `subq-savant-1.4`), asking for structured JSON findings:

Note: the CLI default is `subq-savant-1.4` (the measured model for the smaller runs); the flagship 1,176,021-token run below used `subq-savant-latest`.

`contradiction | superseded-decision | dangling-thread | timeline-break`

Each finding carries both verbatim quotes, `file:line` positions, an
explanation, and a confidence score. Before reporting, every finding is
validated locally: schema check, **verbatim-quote check**, and
**exact-position check** against the corpus, so hallucinated evidence is
flagged instead of presented as verified. Duplicates of the same
evidence pair are collapsed. Output: `findings.json`, `report.md`, and a
two-column evidence `report.html`.

Two prompt details matter:

- A strict **taxonomy decision order** (date conflict →
  timeline-break; explicit replacement + old value still relied on →
  superseded-decision; open commitment → dangling-thread; else
  contradiction). Adding it took kind accuracy from 8/15 to 30/30
  between the 20k and 140k runs.
- An explicitly superseded decision with nothing still relying on the
  old value is healthy history, **not** a finding, the false-positive
  trap naive diffing falls into. Every corpus here plants healthy
  supersessions that must not be flagged; the live runs did not flag them.

### Live run on your own archive

Get your own key at console.subq.ai. The key is read from the
environment only; it is never printed, stored, or committed.

```bash
# dry-run: builds the one-shot prompt, prints sizes, no API call
python3 auditor.py path/to/archive

# live: ONE Savant request over the whole archive
SUBQ_API_KEY=<your-key> python3 auditor.py path/to/archive --live

# options: --model subq-savant-latest   --temperature 0   --out out/
```

Send only data you are allowed to send; API usage is your own cost.
Findings need human review, the quote gate catches invented evidence,
not wrong interpretation.

## Flagship: one request over 1,176,021 tokens

A deterministic synthetic corpus of 24 files (29,871 lines,
4,247,049 ingested chars) with **40 planted findings** (24
contradictions, 6 superseded decisions still relied on, 5 timeline
breaks, 5 dangling threads) plus 4 healthy explicit supersessions that
must not be flagged. Side A of each pair sits in the first half of the
archive, side B in the second half. The whole archive went to Savant
(`subq-savant-latest`, temperature 1) in **one request**, 318.6s.

| metric | result |
|---|---|
| prompt tokens (API usage) | **1,176,021** |
| completion / reasoning / total | 21,991 / 17,104 / 1,198,012 |
| planted findings matched | **40/40** |
| kind exact | **40/40** |
| false positives / missed | **0 / 0** |
| citation tiers (local gate) | **A 39, B 0, C 1 (offline rescore; raw run-time scoring A29 B5 C6)** |
| citations exact at cited line | **74/75** |

Tier A = quote and position exact as cited; B = quote verbatim,
position off (repairable); C = quote not verbatim. The single tier-C
finding cited the exact position but wrote the wrong agent name in one
quote (`14-cargo-manifest.md:L283`), the local gate caught it, which
is the point of the gate. We do not report a bare recall number:
citation honesty is assigned by the gate, not by model confidence.

Reproduce or re-verify:

```bash
python3 flagship/generate_flagship.py    # deterministic corpus (seed 20261212)
python3 flagship/run_flagship.py --dry   # prompt_chars=4248312, no API call
python3 flagship/rescore.py              # offline score of preserved artefacts
SUBQ_API_KEY=<your-key> python3 flagship/run_flagship.py   # fresh live run
```

The runner streams the response, persists the raw response and usage
under `flagship/out/` **before** parsing (a parse failure never loses a
run), and refuses to rerun while `flagship/out/run-started.json` exists,
so a duplicate million-token request cannot fire by accident. It uses
`flagship/auditor_snapshot.py`, the exact prompt/validation code that
produced the preserved artefacts; `auditor.py` at the root is the
current, stricter version.

One transparency note: the in-run scorer printed tiers A29 B5 C6
(preserved unchanged in `flagship/out/run.log`). That scorer mis-tiered
superseded-decision evidence pairs and single-sided dangling threads.
The corrected offline rescore (A39 B0 C1) is what `rescore.py`
recomputes from the raw artefacts, and the independent exact-line
citation check (74/75) backs it.

## Supporting live runs (synthetic, artefacts in `results/`)

| archive | prompt tokens | planted | matched | kind exact | quotes verbatim |
|---|---|---|---|---|---|
| squad (5 files) | 20,181 | 15 | 15/15 | 8/15 (before taxonomy fix) | 15/15 |
| held-out prose (4 files, paraphrased, no `key=value`, 8 hard negatives) | 61,617 | 10 | 10/10 | 10/10 | 10/10 |
| large (8 files) | 140,758 | 30 | 30/30 | 30/30 | 30/30 |
| **flagship (24 files)** | **1,176,021** | **40** | **40/40** | **40/40** | **74/75 citations** |

Score any preserved run yourself, e.g.
`python3 bench/score.py results/live-large/findings.json examples/large-archive/ground-truth.json`.

We also disclose the runs that were **not** perfect: at 755,066 prompt
tokens the same framework matched 37/40 in two runs (tier A only 24/40
and 20/40 as cited, the rest position repairs), and at 440,903 prompt
tokens it matched 32/40 (tier A 28, B 4). Raw artefacts for those two
sizes are not included in this package; they are reported in
[RESULTS.md](RESULTS.md) as context, not as verified evidence. The
flagship result is one run, temperature-1 variance is real, and
`--temperature 0` is available for repeatability checks.

## Why chunking cannot see these pairs (dry-run ceiling)

`bench/bench.py` plants 24 contradiction pairs at known distances
(200–45,000 chars apart) in a 307,930-char synthetic corpus and measures
a deterministic detector under different visibility regimes. This is a
**structural ceiling, not a model score**: a pair can only be found if
both sides fall inside one context window. No API call is made.

| regime | overall | near (<4k) | far (≥4k) | very far (≥16k) |
|---|---|---|---|---|
| **one-shot (whole corpus)** | **24/24** | **10/10** | **14/14** | **6/6** |
| chunk 2,000 chars | 3/24 | 3/10 | 0/14 | 0/6 |
| chunk 2,000 + 25% overlap | 4/24 | 4/10 | 0/14 | 0/6 |
| chunk 4,000 chars | 6/24 | 6/10 | 0/14 | 0/6 |
| chunk 4,000 + 25% overlap | 7/24 | 7/10 | 0/14 | 0/6 |
| chunk 8,000 chars | 10/24 | 8/10 | 2/14 | 0/6 |
| chunk 8,000 + 25% overlap | 11/24 | 9/10 | 2/14 | 0/6 |
| chunk 16,000 chars | 14/24 | 9/10 | 5/14 | 0/6 |
| chunk 16,000 + 25% overlap | 16/24 | 10/10 | 6/14 | 0/6 |

Even near pairs are lost when they straddle a chunk boundary, and no
chunk size tested can contain a pair ≥16k chars apart. Reproduce with
`python3 bench/bench.py`.

## Usefulness

Anywhere stale decisions hide far from their replacements: multi-agent
memory and operation logs, monorepo decision history, multi-book
continuity, compliance and policy archives, long-running project
wikis. The output is an evidence report a human can adjudicate in
minutes, both quotes, exact positions, and a verification badge -
instead of a chat answer you have to trust.

## Layout

```
auditor.py                    ingest + one-shot prompt + validation gate + reports
demo.py                       one-command offline demo (no key)
bench/                        deterministic generators, scorer, visibility bench
examples/                     synthetic squad / large / held-out archives + ground truth
results/                      preserved live-run artefacts (20k / 61k / 140k)
flagship/                     1.17M-token corpus, runner, snapshot, raw artefacts
flagship/rescore.py           offline re-verification of the flagship run
tests/test_auditor.py         17 stdlib unit tests
tools/make_video.py           renders demo.mp4 from repo artefacts
demo.mp4                      78s demo video (1920x1080, captions burned in)
RESULTS.md                    every number, labelled live / dry-run / reported
VERIFICATION.md               commands run to verify this package
```

## Limitations (honest)

- All live results are synthetic archives with planted findings; real
  archives are messier. The structured corpora use explicit
  `key = value` lines; the held-out archive removes that pattern
  (paraphrased prose, aliases, hard negatives) but is still synthetic.
- The flagship is a **single run at temperature 1** on
  `subq-savant-latest`; smaller runs used `subq-savant-1.4`. No
  statistical guarantee is claimed.
- Findings need human review; confidence is model-reported. The quote
  gate catches invented evidence, not wrong interpretation.
- Token estimates in dry-run output are chars/4 approximations; token
  counts in results tables are API-reported usage.
- One request means the whole archive leaves your machine. Send only
  data you are allowed to send.
- Before `--live`, a local secret scan checks the corpus for
  credential-shaped strings (private keys, cloud/GitHub/API tokens,
  bearer tokens, JWTs, URL credentials, assigned secrets) and refuses
  to send on any hit, reporting only file:line + pattern name, never
  the value. Override with `--allow-secrets` only for known false
  positives. The scan is a safety net, not a guarantee: review your
  corpus before sending. The archive delimiter carries a random
  per-run nonce so corpus text cannot forge the end marker.

## Licence

MIT, see [LICENSE](LICENSE). Copyright (c) 2026 NeuGI contributors.

## Evidence, visualised

![Continuity Auditor evidence](docs/assets/evidence.png)

![Continuity Auditor pipeline](docs/assets/flow.svg)

Product mark: [logo.svg](docs/assets/logo.svg) · [logo.png](docs/assets/logo.png) · [social preview](docs/assets/social-preview.png)

## Pipeline at a glance

```mermaid
flowchart LR
    A["Archive folder"] --> B["Assemble and secret-scan"]
    B --> C["One Savant request"]
    C --> D["Quote and position gate"]
    D --> E["Evidence report"]
```

## Sibling NeuGI auditors

- [Continuity Auditor](https://github.com/neugi-lab/continuity-auditor): 1,176,021 tokens, 40/40 planted findings, 0 false positives.
- [Squad Brain Audit](https://github.com/neugi-lab/squad-brain-audit): 1,240,892 tokens, canaries 3/3, quote-verified contradictions.
- [Sales History Auditor](https://github.com/neugi-lab/sales-history-auditor): 835,617 tokens, 5 findings, 5/5 citations verified.


## Contributing

Issues and pull requests are welcome. Please keep claims reproducible:
new numbers need a raw artifact or an offline command that regenerates
them. See [CONTRIBUTING.md](CONTRIBUTING.md) and
[SECURITY.md](SECURITY.md). Release history is in
[CHANGELOG.md](CHANGELOG.md).

## Citation

If you use this work, cite the repository:
`https://github.com/neugi-lab/continuity-auditor` (NeuGI, 2026, MIT).
