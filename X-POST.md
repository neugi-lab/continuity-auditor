# X post drafts — One-Shot Continuity Auditor

Status: DRAFT ONLY. Do not post until the repo URL is live and the
video is attached. Replace `https://github.com/neugi-lab/continuity-auditor` before posting. Every number
below is from the preserved flagship artefacts (`flagship/out/`,
re-verifiable with `python3 flagship/rescore.py`).

## Primary post (attach demo.mp4)

1,176,021 tokens. One @subquadratic Savant request. 40/40 hidden
contradictions found, 0 false positives.

Our continuity auditor reads the whole archive at once — because
retrieval can't query for a pair nobody knows exists.

https://github.com/neugi-lab/continuity-auditor #BuiltWithSavant #contest

## Long-form variant (if the account can post long-form)

Most RAG demos ask questions you already know. We built the opposite:
a continuity auditor that reads an ENTIRE archive — 1,176,021 tokens —
in one @subquadratic Savant request and finds contradictions nobody
knew to search for.

40/40 planted findings. 0 false positives. Every quote verified
verbatim locally, citation tiers published honestly (A 39/40, C 1 —
the gate caught the one wrong name).

Repo + raw artefacts: https://github.com/neugi-lab/continuity-auditor
#BuiltWithSavant #contest

## Optional thread follow-ups

1/ How it works: the whole archive goes into ONE Savant request — no
chunking, no embeddings, no candidate-generation stage. Findings come
back as structured JSON: both quotes, file:line positions, kind
(contradiction / superseded decision / dangling thread / timeline
break), confidence.

2/ Why not chunk it? We measured the structural ceiling: with 24
planted pairs up to 45k chars apart, no chunk size up to 16k chars can
even contain a very-far pair (0/6). One-shot visibility: 24/24.
Bench is in the repo, dry-run, no API call.

3/ Honest limits: synthetic corpora with planted ground truth, flagship
is a single run at temperature 1, and we publish the degradation runs
(37/40 at 755k tokens, tier A 24 and 20) in RESULTS.md. Raw artefacts
included — re-score everything offline: `python3 flagship/rescore.py`

## Alt text for the video

Demo of the One-Shot Continuity Auditor: 1,176,021 tokens in one SubQ
Savant request, 40 of 40 planted continuity findings matched, 0 false
positives, citations verified verbatim (tier A 39, C 1). Shows the
offline demo, the evidence report, and the chunking visibility bench.
Synthetic corpus; single run at temperature 1.
