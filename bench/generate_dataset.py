#!/usr/bin/env python3
"""Generate the synthetic demo archive + ground truth (deterministic).

A fictional multi-agent squad's memory archive: months of decision logs,
ops notes, and handoffs across several files. Contradictions, superseded
decisions, dangling threads, and timeline breaks are planted at known
positions, far apart, among consistent filler and healthy supersessions
(explicitly marked, must NOT be flagged). No real people, projects, or
data: every name here is invented for this benchmark.

Usage: python3 bench/generate_dataset.py [out_dir]
Default out_dir: examples/squad-archive
Writes *.md archive files + ground-truth.json (json is not ingested by
auditor.py, which only reads .md/.txt).
"""
import json
import pathlib
import random
import sys

SEED = 20261212
AGENTS = ["ara", "bimo", "citra", "dimas", "eka", "fajar"]
TOPICS = ["harbour schedule", "market prices", "ferry maintenance",
          "archive shelving", "weather over the strait", "lantern stock",
          "ticket ledger", "dock lighting", "rice delivery",
          "signal flags", "tide tables", "warehouse rota"]

# (key, value_a, value_b, kind) -- planted conflicts. Structured lines so
# the offline mock detector can exercise the pipeline; free-text variants
# of the same facts are woven into prose notes around them.
PLANTED = [
    ("deploy_window", "02:00", "04:30", "contradiction"),
    ("ferry_capacity", "120", "80", "contradiction"),
    ("archive_owner", "ara", "citra", "contradiction"),
    ("backup_retention_days", "30", "7", "contradiction"),
    ("gate_opens", "dawn", "dusk", "contradiction"),
    ("ticket_price_coins", "15", "25", "contradiction"),
    ("oncall_lead", "bimo", "fajar", "contradiction"),
    ("db_engine", "sqlite", "postgres", "superseded-decision"),
    ("report_cadence", "daily", "weekly", "superseded-decision"),
    ("model_tier", "small", "large", "superseded-decision"),
    ("festival_date", "2026-03-14", "2026-03-21", "timeline-break"),
    ("audit_deadline", "2026-04-01", "2026-03-15", "timeline-break"),
]
DANGLING = [
    "TODO(ara): confirm whether the north dock lanterns were ever replaced.",
    "OPEN QUESTION: who owns the lost-and-found ledger after March?",
    "COMMITMENT: bimo to publish the tide-table errata -- no follow-up yet.",
]
HEALTHY = [  # explicitly superseded: healthy history, NOT findings
    ("cache_ttl_seconds", "300", "900"),
    ("log_level", "info", "debug"),
]


def filler(rng, n, day):
    out = []
    for _ in range(n):
        out.append(f"- [{day}] [{rng.choice(AGENTS)}] routine note on "
                   f"{rng.choice(TOPICS)}; nothing decided, nothing changed.")
    return out


def generate(out_dir: pathlib.Path) -> dict:
    rng = random.Random(SEED)
    files = {name: [] for name in
             ("01-decisions.md", "02-ops-log.md", "03-handoffs.md",
              "04-reviews.md", "05-planning.md")}
    truth = []

    def plant(fname, key, value, day, agent, note):
        files[fname].append(f"- [{day}] [{agent}] {key} = {value}  ({note})")
        return f"{fname}:L{len(files[fname])}"

    # Month 1-2: first statements, buried in filler.
    files["01-decisions.md"] += ["# Squad decisions (synthetic archive)", ""]
    for i, (key, va, vb, kind) in enumerate(PLANTED):
        files["01-decisions.md"] += filler(rng, rng.randint(14, 26),
                                           f"2026-01-{3 + i:02d}")
        pos = plant("01-decisions.md", key, va, f"2026-01-{3 + i:02d}",
                    AGENTS[i % len(AGENTS)], "agreed in review")
        truth.append({"key": key, "kind": kind, "value_a": va,
                      "value_b": vb, "position_a": pos})
    for key, va, vb in HEALTHY:
        files["01-decisions.md"] += filler(rng, 10, "2026-01-20")
        plant("01-decisions.md", key, va, "2026-01-20", "ara", "initial")

    files["02-ops-log.md"] += ["# Ops log (synthetic)", ""]
    for d in DANGLING:
        files["02-ops-log.md"] += filler(rng, 16, "2026-02-02")
        files["02-ops-log.md"].append(f"- [2026-02-02] {d}")
        truth.append({"key": d[:32], "kind": "dangling-thread",
                      "position_a": f"02-ops-log.md:L{len(files['02-ops-log.md'])}"})
    files["02-ops-log.md"] += filler(rng, 60, "2026-02-10")

    # Month 3-5: second statements, far from the first, other files.
    targets = ["03-handoffs.md", "04-reviews.md", "05-planning.md"]
    for name in targets:
        files[name] += [f"# {name[3:-3].title()} (synthetic)", ""]
    for i, t in enumerate([x for x in truth if "value_b" in x]):
        fname = targets[i % len(targets)]
        files[fname] += filler(rng, rng.randint(18, 34), f"2026-0{3 + i % 3}-11")
        t["position_b"] = plant(fname, t["key"], t["value_b"],
                                f"2026-0{3 + i % 3}-11",
                                AGENTS[(i + 2) % len(AGENTS)],
                                "per latest sync")
    for key, va, vb in HEALTHY:
        files["04-reviews.md"] += filler(rng, 12, "2026-04-01")
        plant("04-reviews.md", key, vb, "2026-04-01", "citra",
              f"supersedes {va}, old value retired everywhere")

    out_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    for name, lines in files.items():
        text = "\n".join(lines) + "\n"
        (out_dir / name).write_text(text, encoding="utf-8")
        total += len(text)
    meta = {"seed": SEED, "synthetic": True, "archive_chars": total,
            "approx_tokens": total // 4, "planted": truth,
            "healthy_supersessions_not_findings":
                [{"key": k, "from": a, "to": b} for k, a, b in HEALTHY],
            "note": "Ground truth for scoring live/mock runs. "
                    "auditor.py ingests only .md/.txt, never this file."}
    (out_dir / "ground-truth.json").write_text(
        json.dumps(meta, indent=2), encoding="utf-8")
    return meta


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else \
        pathlib.Path(__file__).parent.parent / "examples" / "squad-archive"
    m = generate(out)
    print(f"wrote {out}: {m['archive_chars']:,} chars "
          f"(~{m['approx_tokens']:,} tokens), "
          f"{len(m['planted'])} planted findings")
