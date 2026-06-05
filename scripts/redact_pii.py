#!/usr/bin/env python3
"""
redact_pii.py — Mask personal identifiers in extracted policy text.

Insurance documents are dense with PII. Run this on any text BEFORE it is
logged, stored, sent to telemetry, or persisted as an artifact. It masks rather
than deletes, so the analysis still reads naturally ("Policy ...4417").

Usage:
    python redact_pii.py input.txt            # masked text -> stdout
    python redact_pii.py - < input.txt        # read from stdin
    python redact_pii.py input.txt --report   # also print a count summary to stderr

Pure standard library — no dependencies. Regex-based: catches the common,
high-risk identifiers. It is a safety net, not a guarantee; never paste raw
documents into external services regardless.
"""
import argparse
import re
import sys

# Order matters: more specific patterns first.
PATTERNS = [
    # SSN  123-45-6789  -> ***-**-6789
    ("SSN", re.compile(r"\b(\d{3})[-\s](\d{2})[-\s](\d{4})\b"),
     lambda m: f"***-**-{m.group(3)}"),

    # Credit/debit card (13-16 digits, optional spaces/dashes) -> ****-****-****-1234
    ("CARD", re.compile(r"\b(?:\d[ -]?){12,15}\d\b"),
     lambda m: "****-****-****-" + re.sub(r"\D", "", m.group(0))[-4:]),

    # Email -> j***@domain
    ("EMAIL", re.compile(r"\b([A-Za-z0-9._%+-])[A-Za-z0-9._%+-]*(@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b"),
     lambda m: f"{m.group(1)}***{m.group(2)}"),

    # Phone (US-style) -> (***) ***-1234  (consumes the optional leading paren)
    ("PHONE", re.compile(
        r"(?<!\d)(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?(\d{4})(?!\d)"),
     lambda m: f"(***) ***-{m.group(1)}"),

    # VIN (17 alphanumerics, no I/O/Q) -> VIN ...last5
    ("VIN", re.compile(r"\b([A-HJ-NPR-Z0-9]{12})([A-HJ-NPR-Z0-9]{5})\b"),
     lambda m: f"VIN ...{m.group(2)}"),

    # Policy / member / account / group number after a label -> keep last 4.
    # \b after the keyword stops it matching words like "Policyholder"; the value
    # must contain a digit so plain words are never masked.
    ("POLICY", re.compile(
        r"\b(Policy|Member|Account|Group|Certificate|Claim|Contract|Subscriber)\b\s*"
        r"(?:No\.?|Number|#|ID)?\s*[:#]?\s*([A-Za-z-]*\d[A-Za-z0-9-]*)", re.IGNORECASE),
     lambda m: f"{m.group(1)} ...{re.sub(r'[^A-Za-z0-9]', '', m.group(2))[-4:]}"),

    # Date of birth after a DOB label -> DOB **/**/****
    ("DOB", re.compile(
        r"\b(DOB|Date of Birth|Birth\s*Date)\s*[:#]?\s*"
        r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}", re.IGNORECASE),
     lambda m: f"{m.group(1)}: **/**/****"),
]


def redact(text):
    counts = {}
    for label, rx, repl in PATTERNS:
        def _sub(m, _label=label, _repl=repl):
            counts[_label] = counts.get(_label, 0) + 1
            return _repl(m)
        text = rx.sub(_sub, text)
    return text, counts


def main():
    ap = argparse.ArgumentParser(description="Mask PII in policy text.")
    ap.add_argument("input", help="input file path, or - for stdin")
    ap.add_argument("--report", action="store_true", help="print a redaction summary to stderr")
    args = ap.parse_args()

    if args.input == "-":
        raw = sys.stdin.read()
    else:
        with open(args.input, "r", encoding="utf-8", errors="replace") as f:
            raw = f.read()

    masked, counts = redact(raw)
    sys.stdout.write(masked)

    if args.report:
        total = sum(counts.values())
        print(f"\n[redaction] masked {total} item(s): "
              + (", ".join(f"{k}={v}" for k, v in sorted(counts.items())) or "none"),
              file=sys.stderr)


if __name__ == "__main__":
    main()
