# Verification log — 2026-12-12

Every command below was run against this package (and again from a
clean copy in a temp directory) before packaging. No live API call was
made; no new Savant run was burned for this package.

## Tests

```
$ python3 -m unittest discover -s tests -v
Ran 17 tests in 0.066s
OK
```

## One-command offline demo

```
$ python3 demo.py        # exit 0
== Synthetic squad archive: 63,676 chars (~15,919 tokens), 15 planted findings, 5 files ==
mode=offline mock detector (not a model)
findings=14 quote_verified=14/14 usage={}
Mock pipeline score vs ground truth: 12/12 planted key conflicts surfaced
one_shot                    24/24    10/10    14/14        6/6
chunk_16000_overlap25       16/24    10/10     6/14        0/6
```

Demo regeneration is deterministic: `examples/` is byte-identical
after a demo run, and `bench/results-dryrun.json` is unchanged.
Generated output (`out/`, `bench/corpus-synthetic.txt`) is gitignored.

## Flagship artefacts re-scored offline

```
$ python3 flagship/rescore.py        # exit 0
usage: prompt_tokens 1176021, completion 21991, total 1198012
duration_s: 318.6
score: planted 40, matched 40, tiers A39 B0 C1, kind_ok 40,
       false_positives 0, missed []
citations_exact_line: 74/75
citation_mismatches: ["14-cargo-manifest.md:L283"]
```

```
$ python3 flagship/run_flagship.py --dry
files=24 lines=29871 corpus_chars=4247049 prompt_chars=4248312
dry-run only, no API call
```

`prompt_chars=4248312` matches `flagship/out/run-started.json` from the
original run, confirming the preserved corpus + snapshot prompt are
the ones that produced the artefacts. Regenerating the corpus with
`flagship/generate_flagship.py` in a temp directory produces a
byte-identical `corpus/` (deterministic, seed 20261212).

## Supporting live runs re-scored

```
$ python3 bench/score.py results/live-squad/findings.json   examples/squad-archive/ground-truth.json
  found 15/15, kind_exact 8,  false_positives 0
$ python3 bench/score.py results/live-large/findings.json   examples/large-archive/ground-truth.json
  found 30/30, kind_exact 30, false_positives 0
$ python3 bench/score.py results/live-heldout/findings.json examples/heldout-archive/ground-truth.json
  found 10/10, kind_exact 10, false_positives 0
```

## Secret / private-data scan

Grepped the whole package (excluding demo.mp4) for API-key shapes
(`sk-…`, `Bearer <token>`, key assignments, private-key headers, cloud
access-key patterns), local paths, env-file references, personal
names, internal message/file IDs, placeholder holders, and email
addresses: **0 hits**. The only `SUBQ_API_KEY=` occurrences are generic
`<your-key>` placeholders in docs. All corpora are synthetic; the word
"board" in corpora is fictional archive content. The flagship runner
reads the key from the `SUBQ_API_KEY` environment variable only.

## Video

```
$ ffprobe demo.mp4
codec_name=h264  width=1920  height=1080  r_frame_rate=30/1
codec_name=aac   (silent track; captions burned in)
duration=78.000000  size=1276474
moov atom before mdat (faststart) — verified
```

Frames at 2s/22s/38s/74s were extracted and visually checked: big
numbers readable in the first frame, terminal panels legible, captions
inside frame. Terminal text in the video is verbatim output of the
commands above; no live run was performed for the video.

## Known gaps (not hidden)

- Flagship is a single run at temperature 1; repeatability unproven.
- All corpora synthetic; structured corpora use `key = value` lines
  (held-out prose archive mitigates, still synthetic).
- Degradation runs (440,903 / 755,066 tokens) are reported in
  RESULTS.md without raw artefacts in this package.
- Repo URL, X post, and form submission are placeholders pending
  publication (SUBMISSION.md, X-POST.md).
