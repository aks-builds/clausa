# Memory & end-to-end follow-ups

This skill doesn't stop at a report. On a local-first assistant with persistent
memory, calendar, tasks, and email, it closes the loop — and gets smarter each
time it sees the user's policies.

## Persistent memory (de-identified)

After analysis, `scripts/followups.py` writes `profile.json`: a **de-identified**
policy profile (type, insurer, term end, valuation basis, gaps + severity, and a
timestamp). No personal identifiers. Import it into the assistant's local memory
(ChromaDB / fastembed). This enables, across sessions:

- **Continuity** — "Last time I flagged you had no flood coverage; did you add
  it?"
- **Year-over-year diff** — when next year's policy arrives, compare profiles:
  did the dwelling limit keep pace? did a deductible jump? did a gap get fixed?
- **Portfolio view** — track all of a household's policies (auto + home + life)
  and spot overlaps or umbrella underlying-limit mismatches across them.

When a prior profile exists in memory, **load it first** and frame the new
analysis as a comparison, not a cold read.

## Calendar — never miss a renewal

`followups.py` emits `renewal.ics` (a dated `VEVENT` with a `VALARM` N days
before `term_end`). Import via CalDAV (Radicale / Nextcloud / Apple / Fastmail)
or `.ics`. The reminder description carries the high-severity gaps so the user
reviews them *before* renewing, when they actually have leverage to change
coverage.

## Tasks & reminders

`tasks.json` is a ready checklist for the assistant's Notes & Tasks:
- "Ask your agent these N questions" (due ~2 weeks, browser ping).
- One task per high-severity gap (due before renewal, ntfy push).
- "Review before renewal" (due `term_end − reminder_days`, email channel).

Map `channel` to the platform's notification routes (ntfy / browser / email).

## Email — draft, don't send

`agent_email.txt` is a ready-to-edit draft of the user's questions to their
insurance agent (IMAP/SMTP). **Draft only** — never auto-send; the user reviews
and sends. This mirrors the platform's "AI assists, you decide" stance.

## Scheduled / agentic use

For users who opt in, a cron-style scheduled task can:
- watch a local "policies" folder and decode new PDFs automatically,
- re-check upcoming renewals weekly and re-surface unaddressed gaps,
- on renewal, diff the new policy against last year's stored profile.

Always keep the human in the loop for anything outbound (email) or financial
(coverage changes). The agent surfaces and reminds; it does not transact.

## Orchestration order

1. `decode.py policy.pdf --workdir run/` → de-identified text + manifest.
2. Model fills `schema.json` from the masked text → `run/decoded.json`.
3. Produce the report (Markdown / `report_template.html`).
4. `followups.py run/decoded.json --outdir run/followups` → ics + tasks + email
   + profile.
5. Import `profile.json` into memory; offer the calendar/task/email artifacts.
