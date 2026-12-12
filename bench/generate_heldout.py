#!/usr/bin/env python3
"""Held-out semantic archive: paraphrased prose, aliases, hard negatives.

No key=value lines, no routine-note template. Planted findings are stated
in varied natural language; consistent repeats, closed TODOs, healthy
supersessions and scope-different values are hard negatives.
Deterministic, synthetic, no real data.
"""
import json, pathlib, random

# (kind, statement_a, statement_b_or_None)
PLANTED = [
 ("contradiction","The harbour ferry is certified to carry one hundred and twenty passengers on every crossing.","Safety briefing notes the same harbour ferry may embark at most eighty people."),
 ("contradiction","Mira owns the release checklist and signs every production deploy.","Deploy authority sits with Jonas; he alone signs production releases."),
 ("contradiction","Backups of the ledger are kept for thirty days before deletion.","Ledger backup copies are purged after one week."),
 ("contradiction","The public cache holds pages for five minutes.","Cached pages stay fresh for fifteen minutes in the public tier."),
 ("superseded-decision","We store records in SQLite; the migration to Postgres replaces that choice for all new writes.","The runbook still tells on-call to open the SQLite file when writes fail."),
 ("superseded-decision","Reports go out weekly, and the new cadence replaces weekly with a daily digest.","The team calendar still blocks Friday for the weekly report nobody replaced there."),
 ("timeline-break","The festival opens on 3 May, a week after tickets close on 26 April.","Ticket sales close on 10 May, after the festival has already opened on 3 May."),
 ("timeline-break","The audit must finish by 1 April so the board can review it on 5 April.","Board review is scheduled for 20 March, before the audit deadline of 1 April."),
 ("dangling-thread","Someone still needs to decide who pays for the damaged pier gate; no owner was named.",None),
 ("dangling-thread","The question of whether night ferries run in winter was left open for the harbour master.",None),
]
NEGATIVES = [
 "The ferry timetable lists four crossings a day, unchanged since spring.",
 "TODO closed: the pier lighting was repaired and signed off by Mira.",
 "The old paper logbook was retired everywhere; the digital log replaced it and nothing references paper anymore.",
 "North pier capacity is forty boats; south pier capacity is sixty boats, different piers.",
 "Cache for private pages lasts one minute, unlike the public tier.",
 "The winter timetable question for buses was answered: buses run all winter.",
 "Mira signed the March deploy while Jonas was on leave, as deputy.",
 "Ledger exports are retained for a year; that is exports, not backups.",
]
FILLER_TOPICS = ["harbour","market","library","ferry","garden","workshop","school","clinic","bakery","station"]
FILLER = [
 "The {t} crew repainted the sign and swept the steps before visitors arrived.",
 "A short meeting at the {t} covered staffing, supplies, and the weekend rota.",
 "Deliveries to the {t} arrived late because the coast road was busy.",
 "Volunteers at the {t} sorted donations and labelled the storage boxes.",
 "The {t} newsletter thanked helpers and listed opening hours for the month.",
 "Rain delayed outdoor work near the {t}, so indoor repairs moved first.",
 "A school group visited the {t} and asked about its history.",
 "The {t} manager ordered gloves, paper, and cleaning supplies for next week.",
]

def generate(out: pathlib.Path):
    rng = random.Random(20261213)
    out.mkdir(parents=True, exist_ok=True)
    files = [[] for _ in range(4)]
    truth = []
    # filler first half
    for i in range(900):
        files[i % 4].append(rng.choice(FILLER).format(t=rng.choice(FILLER_TOPICS)))
    pos = {}
    for idx,(kind,a,b) in enumerate(PLANTED):
        fa, fb = idx % 4, (idx+2) % 4
        files[fa].append(a); pos[(idx,'a')] = (fa, len(files[fa]))
        if b:
            # second side much later: pad file fb
            for j in range(220):
                files[fb].append(rng.choice(FILLER).format(t=rng.choice(FILLER_TOPICS)))
            files[fb].append(b); pos[(idx,'b')] = (fb, len(files[fb]))
    for i,n in enumerate(NEGATIVES):
        files[i % 4].append(n)
    for i in range(900):
        files[i % 4].append(rng.choice(FILLER).format(t=rng.choice(FILLER_TOPICS)))
    names=[]
    for i,lines in enumerate(files):
        name=f"0{i+1}-notes.md"; names.append(name)
        (out/name).write_text("# Notes\n"+"\n".join(f"- {ln}" for ln in lines)+"\n")
    # line numbers: header is line1, first bullet line2
    for idx,(kind,a,b) in enumerate(PLANTED):
        fa,la = pos[(idx,'a')]
        entry={"kind":kind,"position_a":f"{names[fa]}:L{la+1}"}
        if b:
            fb,lb = pos[(idx,'b')]; entry["position_b"]=f"{names[fb]}:L{lb+1}"
        truth.append(entry)
    meta={"planted":truth,"hard_negatives":len(NEGATIVES),"synthetic":True}
    (out/"ground-truth.json").write_text(json.dumps(meta,indent=2))
    return meta

if __name__=="__main__":
    import sys
    m=generate(pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "examples/heldout-archive"))
    print(f"heldout planted={len(m['planted'])} hard_negatives={m['hard_negatives']}")
