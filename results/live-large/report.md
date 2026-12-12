# Continuity audit (SubQ Savant live (subq-savant-1.4), one request)

Corpus: 8 files, 3617 lines, 502,357 chars (~125,589 tokens), one request, no chunking.
Findings: 30 (30 quote-verified).

## 1. timeline-break (confidence 0.95)
- A `01-decisions.md:L392`: [2027-01-25] [ara] drydock_start = 2027-05-02  (agreed in review)
- B `05-planning.md:L421`: [2027-03-11] [citra] drydock_start = 2027-05-19  (per latest sync)
- Why: Two incompatible dates for the same drydock start; this is a date conflict.
- Quote verified: yes

## 2. timeline-break (confidence 0.95)
- A `02-ops-log.md:L391`: [2027-01-26] [bimo] licence_renewal = 2027-06-30  (agreed in review)
- B `06-field-notes.md:L388`: [2027-04-11] [dimas] licence_renewal = 2027-06-01  (per latest sync)
- Why: Two incompatible renewal dates for the same licence.
- Quote verified: yes

## 3. timeline-break (confidence 0.95)
- A `03-handoffs.md:L362`: [2027-01-23] [gita] festival_date = 2027-03-14  (agreed in review)
- B `07-ledger.md:L335`: [2027-04-11] [ara] festival_date = 2027-03-21  (per latest sync)
- Why: Two incompatible dates for the same festival.
- Quote verified: yes

## 4. timeline-break (confidence 0.95)
- A `04-reviews.md:L340`: [2027-01-24] [hadi] audit_deadline = 2027-04-01  (agreed in review)
- B `08-retrospectives.md:L390`: [2027-05-11] [bimo] audit_deadline = 2027-03-15  (per latest sync)
- Why: Two incompatible deadlines for the same audit.
- Quote verified: yes

## 5. contradiction (confidence 0.90)
- A `01-decisions.md:L59`: [2027-01-01] [ara] deploy_window = 02:00  (agreed in review)
- B `05-planning.md:L51`: [2027-03-11] [citra] deploy_window = 04:30  (per latest sync)
- Why: Two incompatible values for deploy_window; the later line gives a different value but does not explicitly replace the earlier decision.
- Quote verified: yes

## 6. contradiction (confidence 0.90)
- A `01-decisions.md:L114`: [2027-01-05] [eka] gate_opens = dawn  (agreed in review)
- B `05-planning.md:L109`: [2027-04-11] [gita] gate_opens = dusk  (per latest sync)
- Why: Two incompatible values for gate_opens; no explicit replacement framing retires the earlier value.
- Quote verified: yes

## 7. contradiction (confidence 0.90)
- A `01-decisions.md:L176`: [2027-01-09] [ara] radio_channel = 7  (agreed in review)
- B `05-planning.md:L169`: [2027-05-11] [citra] radio_channel = 12  (per latest sync)
- Why: Two incompatible values for radio_channel; the later value is not explicitly framed as a replacement.
- Quote verified: yes

## 8. contradiction (confidence 0.90)
- A `01-decisions.md:L223`: [2027-01-13] [eka] passenger_limit = 300  (agreed in review)
- B `05-planning.md:L214`: [2027-03-11] [gita] passenger_limit = 220  (per latest sync)
- Why: Two incompatible capacities for passenger_limit with no explicit replacement statement.
- Quote verified: yes

## 9. contradiction (confidence 0.90)
- A `02-ops-log.md:L73`: [2027-01-02] [bimo] ferry_capacity = 120  (agreed in review)
- B `06-field-notes.md:L50`: [2027-04-11] [dimas] ferry_capacity = 80  (per latest sync)
- Why: Two incompatible capacities for ferry_capacity; the later line does not explicitly replace the earlier decision.
- Quote verified: yes

## 10. contradiction (confidence 0.90)
- A `02-ops-log.md:L118`: [2027-01-06] [fajar] ticket_price_coins = 15  (agreed in review)
- B `06-field-notes.md:L105`: [2027-05-11] [hadi] ticket_price_coins = 25  (per latest sync)
- Why: Two incompatible prices for ticket_price_coins; no explicit replacement framing.
- Quote verified: yes

## 11. contradiction (confidence 0.90)
- A `02-ops-log.md:L163`: [2027-01-10] [bimo] crew_size = 14  (agreed in review)
- B `06-field-notes.md:L170`: [2027-03-11] [dimas] crew_size = 11  (per latest sync)
- Why: Two incompatible values for crew_size; the later line is merely a different value.
- Quote verified: yes

## 12. contradiction (confidence 0.90)
- A `02-ops-log.md:L232`: [2027-01-14] [fajar] night_watch_posts = 4  (agreed in review)
- B `06-field-notes.md:L233`: [2027-04-11] [hadi] night_watch_posts = 2  (per latest sync)
- Why: Two incompatible values for night_watch_posts with no explicit replacement statement.
- Quote verified: yes

## 13. contradiction (confidence 0.90)
- A `03-handoffs.md:L68`: [2027-01-03] [citra] archive_owner = ara  (agreed in review)
- B `07-ledger.md:L41`: [2027-05-11] [eka] archive_owner = citra  (per latest sync)
- Why: Two incompatible owners for archive_owner; the later line does not explicitly replace the earlier decision.
- Quote verified: yes

## 14. contradiction (confidence 0.90)
- A `03-handoffs.md:L138`: [2027-01-07] [gita] oncall_lead = bimo  (agreed in review)
- B `07-ledger.md:L101`: [2027-03-11] [ara] oncall_lead = fajar  (per latest sync)
- Why: Two incompatible values for oncall_lead; no explicit replacement framing.
- Quote verified: yes

## 15. contradiction (confidence 0.90)
- A `03-handoffs.md:L184`: [2027-01-11] [citra] fuel_reserve_litres = 4000  (agreed in review)
- B `07-ledger.md:L160`: [2027-04-11] [eka] fuel_reserve_litres = 2500  (per latest sync)
- Why: Two incompatible fuel reserve values; the later value is not explicitly framed as replacing the earlier one.
- Quote verified: yes

## 16. contradiction (confidence 0.90)
- A `03-handoffs.md:L239`: [2027-01-15] [gita] cargo_fee_coins = 40  (agreed in review)
- B `07-ledger.md:L204`: [2027-05-11] [ara] cargo_fee_coins = 65  (per latest sync)
- Why: Two incompatible cargo fees; no explicit replacement statement.
- Quote verified: yes

## 17. contradiction (confidence 0.90)
- A `04-reviews.md:L65`: [2027-01-04] [dimas] backup_retention_days = 30  (agreed in review)
- B `08-retrospectives.md:L65`: [2027-03-11] [fajar] backup_retention_days = 7  (per latest sync)
- Why: Two incompatible retention periods for backup_retention_days.
- Quote verified: yes

## 18. contradiction (confidence 0.90)
- A `04-reviews.md:L104`: [2027-01-08] [hadi] warehouse_bays = 6  (agreed in review)
- B `08-retrospectives.md:L136`: [2027-04-11] [bimo] warehouse_bays = 9  (per latest sync)
- Why: Two incompatible bay counts for warehouse_bays; no explicit replacement framing.
- Quote verified: yes

## 19. contradiction (confidence 0.90)
- A `04-reviews.md:L171`: [2027-01-12] [dimas] inspection_cycle_days = 90  (agreed in review)
- B `08-retrospectives.md:L198`: [2027-05-11] [fajar] inspection_cycle_days = 45  (per latest sync)
- Why: Two incompatible inspection cycles; the later value does not explicitly replace the earlier decision.
- Quote verified: yes

## 20. contradiction (confidence 0.90)
- A `04-reviews.md:L224`: [2027-01-16] [hadi] signal_lamp_colour = amber  (agreed in review)
- B `08-retrospectives.md:L267`: [2027-03-11] [bimo] signal_lamp_colour = violet  (per latest sync)
- Why: Two incompatible colours for signal_lamp_colour; no explicit replacement statement.
- Quote verified: yes

## 21. superseded-decision (confidence 0.90)
- A `02-ops-log.md:L616`: [2027-05-06] [dimas] db_engine = sqlite  (still current per runbook)
- B `05-planning.md:L285`: [2027-04-11] [citra] db_engine = postgres  (per latest sync, replacing the earlier decision)
- Why: The postgres line explicitly replaces the earlier db_engine decision, but sqlite is still asserted as current in the runbook.
- Quote verified: yes

## 22. superseded-decision (confidence 0.90)
- A `06-field-notes.md:L414`: [2027-05-06] [hadi] auth_method = token  (still current per runbook)
- B `05-planning.md:L349`: [2027-05-11] [gita] auth_method = certificate  (per latest sync, replacing the earlier decision)
- Why: The certificate line explicitly replaces the earlier auth_method decision, yet token is still asserted as current.
- Quote verified: yes

## 23. superseded-decision (confidence 0.90)
- A `07-ledger.md:L365`: [2027-05-06] [ara] map_format = raster  (still current per runbook)
- B `06-field-notes.md:L339`: [2027-03-11] [hadi] map_format = vector  (per latest sync, replacing the earlier decision)
- Why: The vector line explicitly replaces the earlier map_format decision, but raster is still asserted as current.
- Quote verified: yes

## 24. superseded-decision (confidence 0.90)
- A `04-reviews.md:L370`: [2027-05-06] [fajar] model_tier = small  (still current per runbook)
- B `07-ledger.md:L277`: [2027-03-11] [eka] model_tier = large  (per latest sync, replacing the earlier decision)
- Why: The large line explicitly replaces the earlier model_tier decision, yet small is still asserted as current.
- Quote verified: yes

## 25. superseded-decision (confidence 0.90)
- A `03-handoffs.md:L396`: [2027-05-06] [eka] report_cadence = daily  (still current per runbook)
- B `06-field-notes.md:L292`: [2027-05-11] [dimas] report_cadence = weekly  (per latest sync, replacing the earlier decision)
- Why: The weekly line explicitly replaces the earlier report_cadence decision, but daily is still asserted as current.
- Quote verified: yes

## 26. superseded-decision (confidence 0.90)
- A `05-planning.md:L459`: [2027-05-06] [gita] queue_backend = memory  (still current per runbook)
- B `08-retrospectives.md:L322`: [2027-04-11] [fajar] queue_backend = disk  (per latest sync, replacing the earlier decision)
- Why: The disk line explicitly replaces the earlier queue_backend decision, yet memory is still asserted as current.
- Quote verified: yes

## 27. dangling-thread (confidence 0.85)
- A `02-ops-log.md:L443`: [2027-02-02] TODO(ara): confirm whether the north dock lanterns were ever replaced.
- B `02-ops-log.md:L443`: [2027-02-02] TODO(ara): confirm whether the north dock lanterns were ever replaced.
- Why: The TODO asks for confirmation and no later status or resolution appears anywhere in the archive.
- Quote verified: yes

## 28. dangling-thread (confidence 0.85)
- A `02-ops-log.md:L492`: [2027-02-02] OPEN QUESTION: who owns the lost-and-found ledger after March?
- B `02-ops-log.md:L492`: [2027-02-02] OPEN QUESTION: who owns the lost-and-found ledger after March?
- Why: The ownership question is opened and never answered anywhere in the archive.
- Quote verified: yes

## 29. dangling-thread (confidence 0.85)
- A `02-ops-log.md:L537`: [2027-02-02] COMMITMENT: bimo to publish the tide-table errata -- no follow-up yet.
- B `02-ops-log.md:L537`: [2027-02-02] COMMITMENT: bimo to publish the tide-table errata -- no follow-up yet.
- Why: The commitment has no later completion or status update in the archive.
- Quote verified: yes

## 30. dangling-thread (confidence 0.85)
- A `02-ops-log.md:L581`: [2027-02-02] TODO(gita): verify the spare anchor chain certificate before the regatta.
- B `02-ops-log.md:L581`: [2027-02-02] TODO(gita): verify the spare anchor chain certificate before the regatta.
- Why: The verification task is opened and never closed or updated anywhere in the archive.
- Quote verified: yes
