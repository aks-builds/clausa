#!/usr/bin/env python3
"""
decode.py — One-command, privacy-first front door for Clausa (insurance policy decoder).

Pipeline (all local, no network):
    extract text  ->  de-identify (mask PII)  ->  emit safe text + manifest

Design principle: coverage limits, deductibles, and exclusions are NOT PII, so
the de-identified copy loses NOTHING analytically. The model — local or remote —
only ever sees the masked text. Your SSN / policy number / DOB / VIN stay out of
the model context entirely.

Usage:
    python decode.py policy.pdf                       # prints de-identified text
    python decode.py policy.pdf --workdir ./run       # also writes artifacts
    python decode.py policy.pdf --password PW --ocr
    python decode.py policy.pdf --keep-full           # also save full text (off by default)

Outputs (when --workdir given):
    <workdir>/redacted_text.txt   <- feed THIS to the model
    <workdir>/manifest.json       <- provenance, integrity hash, redaction counts
    <workdir>/full_text.txt       <- only if --keep-full (PII inside; you opted in)

Exit codes: 0 ok · 2 error · 3 locked · 4 scanned (needs OCR/paste)
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract_policy import extract           # noqa: E402
from redact_pii import redact                # noqa: E402


def eprint(*a):
    print(*a, file=sys.stderr)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Privacy-first policy decode orchestrator.")
    ap.add_argument("pdf")
    ap.add_argument("--password", default=None)
    ap.add_argument("--max-pages", type=int, default=0)
    ap.add_argument("--ocr", action="store_true")
    ap.add_argument("--workdir", default=None, help="write artifacts here")
    ap.add_argument("--keep-full", action="store_true",
                    help="also write the un-redacted text (contains PII)")
    args = ap.parse_args()

    if not os.path.isfile(args.pdf):
        eprint(f"ERROR: no such file: {args.pdf}")
        sys.exit(2)

    try:
        meta, pages = extract(args.pdf, args.password, args.max_pages, args.ocr)
    except PermissionError as e:
        eprint(f"LOCKED: {e}")
        sys.exit(3)
    except Exception as e:
        eprint(f"ERROR: {e}")
        sys.exit(2)

    if meta["likely_scanned"]:
        eprint("SCANNED: no extractable text. Re-run with --ocr (needs tesseract) "
               "or paste the key pages. Not guessing contents.")
        sys.exit(4)

    full_text = "\n".join(p["text"] for p in pages)
    redacted, counts = redact(full_text)

    manifest = {
        "tool": "clausa/decode.py",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_file": meta["file"],
        "source_sha256": sha256_file(args.pdf),
        "size_mb": meta["size_mb"],
        "page_count": meta["page_count"],
        "pages_processed": meta["pages_processed"],
        "ocr_used": meta["ocr_used"],
        "privacy_mode": "redacted (analysis runs on de-identified text)",
        "redaction_counts": counts,
        "retention": "none — caller is responsible for deleting artifacts after use",
    }

    if args.workdir:
        os.makedirs(args.workdir, exist_ok=True)
        with open(os.path.join(args.workdir, "redacted_text.txt"), "w", encoding="utf-8") as f:
            f.write(redacted)
        with open(os.path.join(args.workdir, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
        if args.keep_full:
            with open(os.path.join(args.workdir, "full_text.txt"), "w", encoding="utf-8") as f:
                f.write(full_text)
            eprint("NOTE: full_text.txt contains PII because you passed --keep-full.")
        eprint(f"Artifacts written to {args.workdir}")

    # Stdout is what the model consumes: the de-identified copy, always.
    print(redacted)
    eprint(f"\n[manifest] {json.dumps(manifest)}")
    sys.exit(0)


if __name__ == "__main__":
    main()
