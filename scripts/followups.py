#!/usr/bin/env python3
"""
followups.py — Turn a decoded policy into actionable, local-first follow-ups.

Reads the final decoded JSON (schema.json shape, after the model fills it) and
emits artifacts that plug straight into a local-first assistant's surfaces:

  renewal.ics    -> Calendar (CalDAV / Radicale / Nextcloud / Apple / Fastmail)
  tasks.json     -> Notes & Tasks (with due dates + ntfy/browser/email channels)
  agent_email.txt-> Email (draft the questions to send your insurance agent)
  profile.json   -> Memory (de-identified policy profile for ChromaDB import)

Everything is generated locally and contains NO PII (the profile is built from
coverage facts, not personal identifiers). Pure standard library.

Usage:
    python followups.py decoded.json --outdir ./followups
    python followups.py decoded.json --reminder-days 30

Expected (minimal) decoded.json shape:
{
  "meta": {"policy_type":"homeowners","insurer":"Acme","term_end":"2026-09-01"},
  "gaps": [{"issue":"No flood coverage","severity":"high"}],
  "questions_for_agent": ["Is my dwelling limit full replacement cost?"]
}
"""
import argparse
import json
import os
import sys
import uuid
from datetime import datetime, timezone, timedelta

DATE_FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%B %d, %Y", "%b %d, %Y", "%d %b %Y"]


def eprint(*a):
    print(*a, file=sys.stderr)


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def ics_escape(s):
    return (s or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def make_ics(meta, gaps, reminder_days):
    term_end = parse_date(meta.get("term_end"))
    if not term_end:
        return None
    ptype = meta.get("policy_type", "insurance")
    insurer = meta.get("insurer", "")
    high = [g["issue"] for g in gaps if g.get("severity") == "high"]
    desc = "Review coverage before renewal."
    if high:
        desc += " High-priority gaps: " + "; ".join(high) + "."
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0",
        "PRODID:-//Insurance Policy Decoder//EN", "CALSCALE:GREGORIAN",
        "BEGIN:VEVENT",
        f"UID:{uuid.uuid4()}@insurance-decoder",
        f"DTSTAMP:{stamp}",
        f"DTSTART;VALUE=DATE:{term_end.strftime('%Y%m%d')}",
        f"SUMMARY:{ics_escape(f'Insurance renewal: {ptype} ({insurer})'.strip())}",
        f"DESCRIPTION:{ics_escape(desc)}",
        "BEGIN:VALARM", f"TRIGGER:-P{int(reminder_days)}D",
        "ACTION:DISPLAY",
        f"DESCRIPTION:{ics_escape(f'{ptype} renewal in {reminder_days} days — review gaps')}",
        "END:VALARM", "END:VEVENT", "END:VCALENDAR",
    ]
    return "\r\n".join(lines) + "\r\n"


def make_tasks(meta, gaps, questions, reminder_days):
    term_end = parse_date(meta.get("term_end"))
    review_due = (term_end - timedelta(days=reminder_days)).isoformat() if term_end else None
    tasks = []
    if questions:
        tasks.append({
            "title": f"Ask insurance agent {len(questions)} coverage questions",
            "due": (datetime.now(timezone.utc).date() + timedelta(days=14)).isoformat(),
            "channel": "browser",
            "notes": questions,
        })
    for g in gaps:
        if g.get("severity") == "high":
            tasks.append({
                "title": f"Address coverage gap: {g['issue']}",
                "due": review_due,
                "channel": "ntfy",
                "notes": [g.get("why_it_matters", "")],
            })
    if term_end:
        tasks.append({
            "title": f"Review {meta.get('policy_type','policy')} before renewal",
            "due": review_due,
            "channel": "email",
            "notes": [f"Policy renews {term_end.isoformat()}."],
        })
    return tasks


def make_email(meta, questions):
    insurer = meta.get("insurer", "my insurer")
    ptype = meta.get("policy_type", "policy")
    body = [
        f"Subject: Questions about my {ptype} ({insurer})",
        "",
        "Hi,",
        "",
        f"I reviewed my {ptype} and have a few questions before I decide on "
        "coverage changes:",
        "",
    ]
    body += [f"  {i}. {q}" for i, q in enumerate(questions, 1)]
    body += ["", "Thanks for your help.", ""]
    return "\n".join(body)


def make_profile(meta, gaps):
    """De-identified policy profile for local memory (ChromaDB import).
    Contains coverage facts only — no personal identifiers."""
    return {
        "kind": "insurance_policy_profile",
        "policy_type": meta.get("policy_type"),
        "insurer": meta.get("insurer"),
        "term_end": meta.get("term_end"),
        "valuation_basis": meta.get("valuation_basis"),
        "gaps": [{"issue": g.get("issue"), "severity": g.get("severity")} for g in gaps],
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "note": "De-identified summary for cross-session tracking and year-over-year diffs.",
    }


def main():
    ap = argparse.ArgumentParser(description="Generate local follow-ups from a decoded policy.")
    ap.add_argument("decoded_json")
    ap.add_argument("--outdir", default="followups")
    ap.add_argument("--reminder-days", type=int, default=30)
    args = ap.parse_args()

    with open(args.decoded_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    meta = data.get("meta", {})
    gaps = data.get("gaps", []) or []
    questions = data.get("questions_for_agent", []) or []

    os.makedirs(args.outdir, exist_ok=True)
    written = []

    ics = make_ics(meta, gaps, args.reminder_days)
    if ics:
        p = os.path.join(args.outdir, "renewal.ics")
        open(p, "w", encoding="utf-8").write(ics)
        written.append(p)
    else:
        eprint("No parseable term_end -> skipping renewal.ics")

    tasks = make_tasks(meta, gaps, questions, args.reminder_days)
    p = os.path.join(args.outdir, "tasks.json")
    json.dump(tasks, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    written.append(p)

    if questions:
        p = os.path.join(args.outdir, "agent_email.txt")
        open(p, "w", encoding="utf-8").write(make_email(meta, questions))
        written.append(p)

    p = os.path.join(args.outdir, "profile.json")
    json.dump(make_profile(meta, gaps), open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    written.append(p)

    eprint("Wrote:\n  " + "\n  ".join(written))


if __name__ == "__main__":
    main()
