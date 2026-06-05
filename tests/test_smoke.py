"""Smoke tests for Clausa — run by CI across Python 3.10-3.12.

Covers the privacy-critical and end-to-end paths:
  * PII redaction masks identifiers but preserves coverage figures
  * PDF extraction works on a generated sample
  * follow-up generation emits a valid calendar, tasks, and a PII-free profile
"""
import os
import sys

import pytest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
sys.path.insert(0, SCRIPTS)

import redact_pii          # noqa: E402
import followups           # noqa: E402


# ---------- redaction ----------

def test_redact_masks_pii_keeps_coverage():
    text = (
        "Policyholder: Jane Q. Public\n"
        "Policy Number: EM-HO-7741209\n"
        "SSN: 123-45-6789\n"
        "DOB: 04/17/1985\n"
        "Email: jane.public@example.com\n"
        "Phone: (813) 555-0142\n"
        "Coverage A - Dwelling: $312,000\n"
        "Hurricane Deductible: 2% ($6,240)\n"
    )
    out, counts = redact_pii.redact(text)
    # PII masked
    assert "123-45-6789" not in out
    assert "***-**-6789" in out
    assert "04/17/1985" not in out
    assert "jane.public@example.com" not in out
    assert counts.get("SSN", 0) >= 1
    # normal words and coverage figures preserved (de-identification is lossless)
    assert "Policyholder" in out
    assert "$312,000" in out
    assert "$6,240" in out


def test_redact_phone_single_paren():
    out, _ = redact_pii.redact("Phone: (813) 555-0142")
    assert "((" not in out
    assert "***-0142" in out


# ---------- extraction ----------

def test_extract_sample_pdf(tmp_path):
    pytest.importorskip("fitz", reason="PyMuPDF not installed")
    import make_sample
    import extract_policy

    pdf = make_sample.build(str(tmp_path / "sample.pdf"))
    meta, pages = extract_policy.extract(pdf)
    assert meta["page_count"] == 3
    assert not meta["likely_scanned"]
    full = "\n".join(p["text"] for p in pages)
    assert "312,000" in full          # coverage figure present
    assert "FLOOD" in full            # exclusion present


# ---------- follow-ups ----------

DECODED = {
    "meta": {"policy_type": "homeowners", "insurer": "Evergreen Mutual",
             "term_end": "2026-09-01", "valuation_basis": "RCV"},
    "gaps": [{"issue": "No flood coverage", "severity": "high",
              "why_it_matters": "Standard HO excludes flood"}],
    "questions_for_agent": ["Is my dwelling limit full replacement cost?"],
}


def test_make_ics_valid():
    ics = followups.make_ics(DECODED["meta"], DECODED["gaps"], 30)
    assert ics.startswith("BEGIN:VCALENDAR")
    assert "BEGIN:VEVENT" in ics and "END:VCALENDAR" in ics
    assert "TRIGGER:-P30D" in ics
    assert "DTSTART;VALUE=DATE:20260901" in ics


def test_make_tasks_and_email():
    tasks = followups.make_tasks(DECODED["meta"], DECODED["gaps"],
                                 DECODED["questions_for_agent"], 30)
    assert len(tasks) >= 2
    email = followups.make_email(DECODED["meta"], DECODED["questions_for_agent"])
    assert email.startswith("Subject:")


def test_profile_is_pii_free():
    prof = followups.make_profile(DECODED["meta"], DECODED["gaps"])
    blob = str(prof)
    assert prof["kind"] == "insurance_policy_profile"
    # de-identified: no personal identifiers leak into the stored profile
    for pii in ("123-45-6789", "Jane", "jane.public@example.com", "Birchwood"):
        assert pii not in blob
