# Continuity audit (SubQ Savant live (subq-savant-1.4), one request)

Corpus: 4 files, 3590 lines, 294,773 chars (~73,693 tokens), one request, no chunking.
Findings: 10 (10 quote-verified, 10 position-verified).
By kind: contradiction=4, superseded-decision=2, dangling-thread=2, timeline-break=2

## 1. contradiction (confidence 0.95)
- A `01-notes.md:L448`: Ledger backup copies are purged after one week.
- B `03-notes.md:L448`: Backups of the ledger are kept for thirty days before deletion.
- Why: Two incompatible retention periods are stated for the same ledger backups.
- Quote verified: yes

## 2. timeline-break (confidence 0.95)
- A `01-notes.md:L670`: Ticket sales close on 10 May, after the festival has already opened on 3 May.
- B `03-notes.md:L670`: The festival opens on 3 May, a week after tickets close on 26 April.
- Why: The ticket close date and the ordering of ticket sales versus the festival opening conflict: 10 May after opening versus 26 April before opening.
- Quote verified: yes

## 3. timeline-break (confidence 0.95)
- A `02-notes.md:L670`: Board review is scheduled for 20 March, before the audit deadline of 1 April.
- B `04-notes.md:L670`: The audit must finish by 1 April so the board can review it on 5 April.
- Why: The board review date is 20 March in one statement and 5 April in the other, and the audit/review ordering also conflicts.
- Quote verified: yes

## 4. superseded-decision (confidence 0.92)
- A `01-notes.md:L449`: We store records in SQLite; the migration to Postgres replaces that choice for all new writes.
- B `03-notes.md:L669`: The runbook still tells on-call to open the SQLite file when writes fail.
- Why: The Postgres migration explicitly replaces SQLite for new writes, but the runbook still relies on SQLite for failure handling.
- Quote verified: yes

## 5. contradiction (confidence 0.92)
- A `02-notes.md:L448`: Cached pages stay fresh for fifteen minutes in the public tier.
- B `04-notes.md:L448`: The public cache holds pages for five minutes.
- Why: The public cache TTL is stated as fifteen minutes in one place and five minutes in another.
- Quote verified: yes

## 6. superseded-decision (confidence 0.92)
- A `02-notes.md:L449`: Reports go out weekly, and the new cadence replaces weekly with a daily digest.
- B `04-notes.md:L669`: The team calendar still blocks Friday for the weekly report nobody replaced there.
- Why: The daily digest explicitly replaces weekly reporting, but the team calendar still relies on the old weekly report schedule.
- Quote verified: yes

## 7. contradiction (confidence 0.90)
- A `02-notes.md:L227`: Mira owns the release checklist and signs every production deploy.
- B `04-notes.md:L447`: Deploy authority sits with Jonas; he alone signs production releases.
- Why: The same deploy-signing authority is assigned incompatibly: Mira signs every deploy versus Jonas alone signs releases.
- Quote verified: yes

## 8. contradiction (confidence 0.88)
- A `01-notes.md:L227`: The harbour ferry is certified to carry one hundred and twenty passengers on every crossing.
- B `03-notes.md:L447`: Safety briefing notes the same harbour ferry may embark at most eighty people.
- Why: Both statements give incompatible passenger limits for the same harbour ferry, with no replacement framing.
- Quote verified: yes

## 9. dangling-thread (confidence 0.85)
- A `01-notes.md:L671`: Someone still needs to decide who pays for the damaged pier gate; no owner was named.
- B `01-notes.md:L671`: Someone still needs to decide who pays for the damaged pier gate; no owner was named.
- Why: An open decision is recorded with no owner, and no later resolution appears anywhere in the archive.
- Quote verified: yes

## 10. dangling-thread (confidence 0.85)
- A `02-notes.md:L671`: The question of whether night ferries run in winter was left open for the harbour master.
- B `02-notes.md:L671`: The question of whether night ferries run in winter was left open for the harbour master.
- Why: The night-ferry winter question is left open; the later winter timetable line answers a bus question, not this one.
- Quote verified: yes
