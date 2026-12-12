# Continuity audit (SubQ Savant live (subq-savant-1.4), one request)

Corpus: 5 files, 733 lines, 66,975 chars (~16,743 tokens), one request, no chunking.
Findings: 15 (15 quote-verified).

## 1. dangling-thread (confidence 0.95)
- A `02-ops-log.md:L19`: TODO(ara): confirm whether the north dock lanterns were ever replaced.
- B `02-ops-log.md:L19`: confirm whether the north dock lanterns were ever replaced.
- Why: The task asks for confirmation, but no later entry anywhere in the archive confirms whether the north dock lanterns were replaced; it remains open.
- Quote verified: yes

## 2. dangling-thread (confidence 0.95)
- A `02-ops-log.md:L36`: OPEN QUESTION: who owns the lost-and-found ledger after March?
- B `02-ops-log.md:L36`: who owns the lost-and-found ledger after March?
- Why: The ownership question is opened and never answered anywhere in the archive; no later entry assigns the lost-and-found ledger.
- Quote verified: yes

## 3. dangling-thread (confidence 0.95)
- A `02-ops-log.md:L53`: COMMITMENT: bimo to publish the tide-table errata -- no follow-up yet.
- B `02-ops-log.md:L53`: no follow-up yet.
- Why: The commitment to publish tide-table errata is opened with no follow-up, and no later entry records publication or closure.
- Quote verified: yes

## 4. timeline-break (confidence 0.90)
- A `01-decisions.md:L241`: festival_date = 2026-03-14  (agreed in review)
- B `04-reviews.md:L85`: festival_date = 2026-03-21  (per latest sync)
- Why: The same festival is assigned two different dates, 2026-03-14 and 2026-03-21; these cannot both be the festival date.
- Quote verified: yes

## 5. timeline-break (confidence 0.90)
- A `01-decisions.md:L265`: audit_deadline = 2026-04-01  (agreed in review)
- B `05-planning.md:L112`: audit_deadline = 2026-03-15  (per latest sync)
- Why: The audit deadline is first 2026-04-01 and later 2026-03-15; the later deadline is earlier than the original and is already in the past when recorded on 2026-05-11.
- Quote verified: yes

## 6. superseded-decision (confidence 0.82)
- A `01-decisions.md:L21`: deploy_window = 02:00  (agreed in review)
- B `03-handoffs.md:L37`: deploy_window = 04:30  (per latest sync)
- Why: The January decision still records 02:00 as the agreed deploy window, while the later handoff sync states 04:30 for the same key; the old decision is not marked retired.
- Quote verified: yes

## 7. superseded-decision (confidence 0.82)
- A `01-decisions.md:L48`: ferry_capacity = 120  (agreed in review)
- B `04-reviews.md:L22`: ferry_capacity = 80  (per latest sync)
- Why: Two different capacities are recorded for the same ferry setting; the later review sync replaces 120 with 80 without retiring the earlier agreed value.
- Quote verified: yes

## 8. superseded-decision (confidence 0.82)
- A `01-decisions.md:L70`: archive_owner = ara  (agreed in review)
- B `05-planning.md:L36`: archive_owner = citra  (per latest sync)
- Why: The archive owner is still recorded as ara in the decisions log, while the later planning sync names citra; the earlier decision remains stated as an agreed value.
- Quote verified: yes

## 9. superseded-decision (confidence 0.82)
- A `01-decisions.md:L97`: backup_retention_days = 30  (agreed in review)
- B `03-handoffs.md:L63`: backup_retention_days = 7  (per latest sync)
- Why: Retention is recorded as 30 days in January and 7 days in the later handoff; the old agreed value is not marked superseded.
- Quote verified: yes

## 10. superseded-decision (confidence 0.82)
- A `01-decisions.md:L116`: gate_opens = dawn  (agreed in review)
- B `04-reviews.md:L44`: gate_opens = dusk  (per latest sync)
- Why: The gate opening time is recorded as dawn and later as dusk for the same key; the earlier decision remains in the archive without a retirement note.
- Quote verified: yes

## 11. superseded-decision (confidence 0.82)
- A `01-decisions.md:L133`: ticket_price_coins = 15  (agreed in review)
- B `05-planning.md:L59`: ticket_price_coins = 25  (per latest sync)
- Why: The ticket price is 15 coins in the January decision and 25 coins in the later planning sync; the old price is still stated as agreed.
- Quote verified: yes

## 12. superseded-decision (confidence 0.82)
- A `01-decisions.md:L159`: oncall_lead = bimo  (agreed in review)
- B `03-handoffs.md:L83`: oncall_lead = fajar  (per latest sync)
- Why: The on-call lead is recorded as bimo and later as fajar; the earlier agreed assignment is not marked retired.
- Quote verified: yes

## 13. superseded-decision (confidence 0.82)
- A `01-decisions.md:L178`: db_engine = sqlite  (agreed in review)
- B `04-reviews.md:L66`: db_engine = postgres  (per latest sync)
- Why: The database engine is sqlite in the decisions log and postgres in the later review sync; both are stated as current values for the same key.
- Quote verified: yes

## 14. superseded-decision (confidence 0.82)
- A `01-decisions.md:L197`: report_cadence = daily  (agreed in review)
- B `05-planning.md:L79`: report_cadence = weekly  (per latest sync)
- Why: Reporting cadence is daily in January and weekly in the later planning sync; the earlier agreed cadence remains recorded.
- Quote verified: yes

## 15. superseded-decision (confidence 0.82)
- A `01-decisions.md:L224`: model_tier = small  (agreed in review)
- B `03-handoffs.md:L110`: model_tier = large  (per latest sync)
- Why: The model tier is small in the decisions log and large in the later handoff; the old tier is still stated as an agreed decision.
- Quote verified: yes
