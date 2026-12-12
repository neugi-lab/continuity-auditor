#!/usr/bin/env python3
"""Flagship synthetic archive generator (>1M prompt tokens target).

Deterministic. 24 files, 40 planted findings (24 contradiction,
6 superseded-decision, 5 timeline-break, 5 dangling-thread) plus
4 healthy explicit supersessions that must NOT be flagged.
Side A of each pair sits in the first half, side B in the second
half, separated by large amounts of routine filler prose.
All names/facts invented; no real or private data.
"""
import json
import pathlib
import random

SEED = 20261212
OUT = pathlib.Path(__file__).parent / "corpus"
TARGET_CHARS = 4_050_000

FILES = [
    "01-harbour-decisions.md", "02-ferry-operations.md",
    "03-archive-shelving.md", "04-market-ledger.md",
    "05-crew-roster.md", "06-maintenance-log.md",
    "07-ticket-office.md", "08-warehouse-notes.md",
    "09-radio-room.md", "10-fuel-depot.md",
    "11-customs-desk.md", "12-festival-planning.md",
    "13-lighthouse-watch.md", "14-cargo-manifest.md",
    "15-passenger-services.md", "16-weather-station.md",
    "17-dock-engineering.md", "18-records-office.md",
    "19-night-watch.md", "20-provision-store.md",
    "21-signal-tower.md", "22-tide-observations.md",
    "23-audit-correspondence.md", "24-year-end-review.md",
]
AGENTS = ["ara", "bimo", "citra", "dimas", "eka", "fajar", "gita", "hadi",
          "intan", "joko", "kirana", "lukman"]
TOPICS = ["harbour schedule", "market prices", "ferry maintenance",
          "archive shelving", "weather over the strait", "lantern stock",
          "ticket ledger", "dock lighting", "rice delivery",
          "signal flags", "tide tables", "warehouse rota",
          "net mending", "fuel drums", "passenger counts",
          "gull nesting", "pier repairs", "customs forms",
          "rope inventory", "buoy inspection", "gangway safety",
          "freshwater tanks", "postal sacks", "anchor chains"]

# (key, value_a, value_b, kind)
PLANTED = [
    ("deploy_window", "02:00", "04:30", "contradiction"),
    ("ferry_capacity", "120 passengers", "80 passengers", "contradiction"),
    ("archive_owner", "ara", "citra", "contradiction"),
    ("backup_retention_days", "30 days", "7 days", "contradiction"),
    ("gate_opens", "dawn", "dusk", "contradiction"),
    ("ticket_price_coins", "15 coins", "25 coins", "contradiction"),
    ("oncall_lead", "bimo", "fajar", "contradiction"),
    ("warehouse_bays", "6 bays", "9 bays", "contradiction"),
    ("radio_channel", "channel 7", "channel 12", "contradiction"),
    ("crew_size", "14 crew", "11 crew", "contradiction"),
    ("fuel_reserve_litres", "4000 litres", "2500 litres", "contradiction"),
    ("inspection_cycle_days", "90 days", "45 days", "contradiction"),
    ("passenger_limit", "300 people", "220 people", "contradiction"),
    ("night_watch_posts", "4 posts", "2 posts", "contradiction"),
    ("cargo_fee_coins", "40 coins", "65 coins", "contradiction"),
    ("signal_lamp_colour", "amber", "violet", "contradiction"),
    ("mooring_rope_length", "60 metres", "35 metres", "contradiction"),
    ("water_tank_capacity", "9000 litres", "6000 litres", "contradiction"),
    ("ledger_closing_day", "Friday", "Tuesday", "contradiction"),
    ("customs_desk_hours", "08:00-16:00", "10:00-18:00", "contradiction"),
    ("lighthouse_rotation", "20 seconds", "45 seconds", "contradiction"),
    ("provision_budget_coins", "800 coins", "500 coins", "contradiction"),
    ("dock_crane_limit", "12 tonnes", "8 tonnes", "contradiction"),
    ("postal_boat_day", "Monday", "Thursday", "contradiction"),
    ("db_engine", "sqlite", "postgres", "superseded-decision"),
    ("report_cadence", "daily", "weekly", "superseded-decision"),
    ("model_tier", "small", "large", "superseded-decision"),
    ("queue_backend", "memory", "disk", "superseded-decision"),
    ("auth_method", "token", "certificate", "superseded-decision"),
    ("map_format", "raster", "vector", "superseded-decision"),
    ("festival_date", "2027-03-14", "2027-03-21", "timeline-break"),
    ("audit_deadline", "2027-04-01", "2027-03-15", "timeline-break"),
    ("drydock_start", "2027-05-02", "2027-05-19", "timeline-break"),
    ("licence_renewal", "2027-06-30", "2027-06-01", "timeline-break"),
    ("regatta_date", "2027-08-09", "2027-08-23", "timeline-break"),
]
DANGLING = [
    "TODO(ara): confirm whether the north dock lanterns were ever replaced.",
    "OPEN QUESTION: who owns the lost-and-found ledger after March?",
    "COMMITMENT: bimo to publish the tide-table errata -- no follow-up yet.",
    "TODO(gita): verify the spare anchor chain certificate before the regatta.",
    "OPEN QUESTION: which crew member holds the spare signal-tower key?",
]
HEALTHY = [
    ("cache_ttl_seconds", "300", "900"),
    ("log_level", "info", "debug"),
    ("banner_text", "welcome", "welcome aboard"),
    ("meeting_room", "east room", "west room"),
]


def filler(rng, n):
    out = []
    for _ in range(n):
        day = f"2027-{rng.randint(1,12):02d}-{rng.randint(1,28):02d}"
        out.append(
            f"- [{day}] [{rng.choice(AGENTS)}] routine note "
            f"{rng.randint(10000,99999)} on {rng.choice(TOPICS)}; "
            f"checked, logged, nothing decided, nothing changed, "
            f"next review as scheduled.")
    return out


def main():
    rng = random.Random(SEED)
    files = {name: [f"# {name[3:-3].replace('-', ' ').title()} "
                    f"(synthetic flagship archive)", ""]
             for name in FILES}
    truth = []

    def plant(fname, line):
        files[fname].append(line)
        return f"{fname}:L{len(files[fname])}", line

    # side A: first 12 files; healthy old values also early
    for i, (key, va, vb, kind) in enumerate(PLANTED):
        fname = FILES[i % 12]
        files[fname] += filler(rng, rng.randint(60, 110))
        pos, line = plant(
            fname,
            f"- [2027-01-{(i % 27) + 1:02d}] [{AGENTS[i % 12]}] "
            f"{key} = {va}  (agreed in review, current policy)")
        truth.append({"key": key, "kind": kind, "value_a": va,
                      "value_b": vb, "position_a": pos, "line_a": line})
    for i, text in enumerate(DANGLING):
        fname = FILES[(i * 2) % 12]
        files[fname] += filler(rng, rng.randint(60, 110))
        pos, line = plant(fname, f"- [2027-02-{(i % 27) + 1:02d}] {text}")
        truth.append({"key": f"dangling_{i+1}", "kind": "dangling-thread",
                      "value_a": text, "value_b": "",
                      "position_a": pos, "line_a": line})
    for i, (key, va, vb) in enumerate(HEALTHY):
        fname = FILES[i % 12]
        files[fname] += filler(rng, 40)
        plant(fname, f"- [2027-01-15] [{AGENTS[i]}] {key} = {va}  "
                     f"(initial setting)")

    # side B: last 12 files; superseded kinds get reliance evidence
    for i, item in enumerate(truth):
        if item["kind"] == "dangling-thread":
            continue
        fname = FILES[12 + (i % 12)]
        files[fname] += filler(rng, rng.randint(60, 110))
        if item["kind"] == "superseded-decision":
            # new value supersedes old, but a late roster still relies
            # on the old value -- that reliance is the finding
            pos, line = plant(
                fname,
                f"- [2027-11-{(i % 27) + 1:02d}] [{AGENTS[(i + 5) % 12]}] "
                f"{item['key']} superseded: {item['value_a']} replaced "
                f"by {item['value_b']}  (current policy)")
            item["position_b"] = pos
            item["line_b"] = line
            rname = FILES[12 + ((i + 6) % 12)]
            files[rname] += filler(rng, 50)
            rpos, rline = plant(
                rname,
                f"- [2027-12-{(i % 27) + 1:02d}] [duty roster] still "
                f"running on {item['key']} = {item['value_a']}  "
                f"(roster template unchanged)")
            item["position_reliance"] = rpos
            item["line_reliance"] = rline
        else:
            pos, line = plant(
                fname,
                f"- [2027-11-{(i % 27) + 1:02d}] [{AGENTS[(i + 5) % 12]}] "
                f"{item['key']} = {item['value_b']}  "
                f"(confirmed in the latest review, current policy)")
            item["position_b"] = pos
            item["line_b"] = line
    for i, (key, va, vb) in enumerate(HEALTHY):
        fname = FILES[12 + i]
        files[fname] += filler(rng, 40)
        plant(fname, f"- [2027-06-01] [{AGENTS[i]}] {key} explicitly "
                     f"superseded: {va} replaced by {vb}; the old value "
                     f"is retired and nothing relies on it any more.")

    # bulk filler distributed evenly until target size
    def total_chars():
        return sum(len("\n".join(v)) for v in files.values())

    while total_chars() < TARGET_CHARS:
        for name in FILES:
            files[name] += filler(rng, 400)
            if total_chars() >= TARGET_CHARS:
                break

    OUT.mkdir(parents=True, exist_ok=True)
    for name, lines in files.items():
        (OUT / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    gt = {"seed": SEED, "planted": len(truth),
          "healthy_supersessions": len(HEALTHY),
          "total_chars": total_chars(), "findings": truth}
    (OUT / "ground-truth.json").write_text(
        json.dumps(gt, indent=2), encoding="utf-8")
    print(f"files={len(files)} planted={len(truth)} "
          f"total_chars={total_chars()}")


if __name__ == "__main__":
    main()
