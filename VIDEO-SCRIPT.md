# Video script — demo.mp4 (78 seconds, 1920×1080)

Rules followed: big numbers in the first seconds; every number labelled
live / dry-run / mock on screen; terminal panels show real output from
this repo (`python3 demo.py`, `python3 flagship/rescore.py`), captured
2026-12-12; the flagship run itself is a preserved artefact, labelled
as recorded — it is not re-run on camera. Captions are burned in; the
voiceover lines below match the burned captions, so the video works
muted or narrated.

| time | on screen | voiceover / caption |
|---|---|---|
| 0–6s | Full-screen: **1,176,021 tokens. One request. 40/40 found · 0 false positives.** Label: SubQ Savant · synthetic corpus · single run, temperature 1 | "1,176,021 tokens. One request. 40 of 40 hidden continuity findings found, zero false positives." |
| 6–16s | Two real corpus lines far apart: `deploy_window = 02:00` (01-harbour-decisions.md:L80, January) vs `deploy_window = 04:30` (13-lighthouse-watch.md:L80, November) | "Two sides of one conflict, in opposite halves of the archive. Retrieval can't query for a pair nobody knows exists." |
| 16–28s | Terminal: `python3 demo.py` real output — offline mock pipeline, 12/12 planted key conflicts, report written. Label: offline demo, mock detector, no API call | "One command, offline, no key: the full pipeline on a synthetic archive. The mock is a stand-in — the live version swaps in one Savant request." |
| 28–42s | Evidence card for the deploy_window finding (both quotes, file:line) + tier panel A39 B0 C1, citations 74/75 | "Every finding quotes both sides with exact positions — and we verify each quote locally. Tier A 39, C 1: the gate caught the one wrong name." |
| 42–54s | Terminal: `python3 flagship/rescore.py` real output — usage 1,176,021 prompt tokens, matched 40/40, kind 40/40, FP 0. Label: recorded live run, re-scored offline | "Don't trust the slide — re-score the preserved artefacts yourself, offline, in one command." |
| 54–66s | Bench table excerpt (real `bench/bench.py` output): one-shot 24/24 vs chunked 3/24–16/24, very-far 0/6. Label: dry-run structural ceiling, no API call | "Chunking can't even contain very-far pairs: 0 of 6 at every size tested. One window sees all 24." |
| 66–78s | Scale table 20k→15/15, 61k→10/10, 140k→30/30, 1,176,021→40/40 + honest note (degradation runs published) + title + #BuiltWithSavant #contest | "Honest tiers, published misses, raw artefacts in the repo. One-Shot Continuity Auditor. Built with Savant." |

## Production notes

- `demo.mp4` in this folder: 1920×1080, H.264, faststart, burned
  captions, silent AAC track (add voiceover from the lines above if
  desired; captions already carry the narration).
- No live API call was made to produce the video; terminal output is
  from the offline demo/rescore/bench commands above.
- Before posting: attach to the X post in X-POST.md after the repo URL
  is live; check the first frame reads at phone size.
