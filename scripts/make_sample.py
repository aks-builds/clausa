#!/usr/bin/env python3
"""
make_sample.py — Generate a SYNTHETIC sample insurance policy PDF for testing/demo.

Produces a 3-page HO-3 homeowners declarations + conditions + exclusions, with
deliberately-seeded fake PII (so you can watch de-identification work) and real
coverage figures that exercise the gap analysis (ACV contents, % hurricane
deductible, missing flood/water-backup, low sublimits).

ALL DATA IS FICTITIOUS. Never replace this with a real document.

Usage:
    python scripts/make_sample.py                 # -> sample_policy.pdf
    python scripts/make_sample.py out/policy.pdf
"""
import argparse
import sys

NAVY = (0.118, 0.227, 0.373)
INK = (0.11, 0.145, 0.188)


def build(path="sample_policy.pdf"):
    import fitz  # PyMuPDF

    doc = fitz.open()

    def page():
        return doc.new_page(width=612, height=792)

    def head(p, t):
        p.draw_rect(fitz.Rect(0, 0, 612, 70), color=None, fill=NAVY)
        p.insert_text((48, 44), t, fontsize=16, color=(1, 1, 1), fontname="hebo")

    def H(p, y, t):
        p.insert_text((48, y), t, fontsize=12, color=NAVY, fontname="hebo")
        return y + 18

    def L(p, y, t, x=48, c=INK, sz=10, bold=False):
        p.insert_text((x, y), t, fontsize=sz, color=c, fontname="hebo" if bold else "helv")
        return y + 15

    # ---------- Page 1: Declarations ----------
    p = page(); head(p, "Evergreen Mutual Insurance  -  Homeowners Declarations")
    y = 100
    y = L(p, y, "POLICY DECLARATIONS PAGE (HO-3)", bold=True, sz=11); y += 4
    y = L(p, y, "Named Insured:      Jane Q. Public")
    y = L(p, y, "Mailing Address:    482 Birchwood Lane, Tampa, FL 33602")
    y = L(p, y, "Policy Number:       EM-HO-7741209")
    y = L(p, y, "SSN:                 123-45-6789")
    y = L(p, y, "Date of Birth:       04/17/1985")
    y = L(p, y, "Email:               jane.public@example.com     Phone: (813) 555-0142")
    y = L(p, y, "Policy Period:       09/01/2025 12:01 AM  to  09/01/2026 12:01 AM")
    y = L(p, y, "Annual Premium:      $2,418.00     Mortgagee: FirstState Bank, Loan #FSB-99320145")
    y += 10
    y = H(p, y, "Section I - Property Coverages")
    y = L(p, y, "Coverage A - Dwelling .......................... $312,000   (Replacement Cost)")
    y = L(p, y, "Coverage B - Other Structures .................. $ 31,200   (10% of Cov A)")
    y = L(p, y, "Coverage C - Personal Property ................. $156,000   (Actual Cash Value)")
    y = L(p, y, "Coverage D - Loss of Use ....................... $ 62,400")
    y += 8
    y = H(p, y, "Section II - Liability Coverages")
    y = L(p, y, "Coverage E - Personal Liability ................ $100,000  each occurrence")
    y = L(p, y, "Coverage F - Medical Payments to Others ........ $  1,000  each person")
    y += 8
    y = H(p, y, "Deductibles")
    y = L(p, y, "All Other Perils ............................... $ 1,000")
    y = L(p, y, "Hurricane / Named Storm ........................ 2%  of Coverage A  ($6,240)")
    y = L(p, y, "Wind/Hail ...................................... 2%  of Coverage A")
    y += 8
    y = H(p, y, "Endorsements / Forms Attached")
    y = L(p, y, "HO-3 (04/91) Special Form;  Ordinance or Law - NOT included")
    y = L(p, y, "Water Backup of Sewers/Drains - NOT included")
    y = L(p, y, "Scheduled Personal Property - none")

    # ---------- Page 2: Sublimits & Conditions ----------
    p = page(); head(p, "Special Limits & Conditions")
    y = 100
    y = H(p, y, "Special Limits of Liability (Coverage C sublimits)")
    y = L(p, y, "Money, bank notes, coins ....................... $    200")
    y = L(p, y, "Jewelry, watches, furs (theft) ................. $  1,500")
    y = L(p, y, "Firearms (theft) ............................... $  2,500")
    y = L(p, y, "Silverware (theft) ............................. $  2,500")
    y = L(p, y, "Business property on premises .................. $  2,500")
    y = L(p, y, "Electronic data / portable electronics ........ $  1,500")
    y += 10
    y = H(p, y, "Loss Settlement")
    y = L(p, y, "Coverage A (Dwelling): Replacement cost, no deduction for depreciation,")
    y = L(p, y, "   provided you insure to at least 80% of full replacement value.")
    y = L(p, y, "Coverage C (Personal Property): ACTUAL CASH VALUE - depreciation is")
    y = L(p, y, "   deducted from contents claims. No replacement-cost endorsement applies.")
    y += 10
    y = H(p, y, "Duties After Loss (conditions)")
    y = L(p, y, "- Give prompt notice to us or our agent.")
    y = L(p, y, "- Protect the property from further damage; make reasonable repairs.")
    y = L(p, y, "- Prepare an inventory of damaged personal property with receipts.")
    y = L(p, y, "- Submit a signed, sworn proof of loss within 60 days of our request.")
    y += 10
    y = H(p, y, "Vacancy")
    y = L(p, y, "If the dwelling is vacant more than 60 consecutive days before a loss,")
    y = L(p, y, "we do not cover vandalism, broken glass, or water/freezing damage.")

    # ---------- Page 3: Exclusions ----------
    p = page(); head(p, "Section I - Exclusions")
    y = 100
    y = L(p, y, "We do not insure for loss caused directly or indirectly by any of the")
    y = L(p, y, "following. Such loss is excluded regardless of any other cause or event")
    y = L(p, y, "contributing concurrently or in any sequence to the loss:")
    y += 8
    y = L(p, y, "1. FLOOD, surface water, waves, tidal water, storm surge, or overflow of", bold=True)
    y = L(p, y, "   a body of water, whether driven by wind or not.", x=60)
    y = L(p, y, "2. EARTH MOVEMENT - earthquake, landslide, mudflow, sinkhole, subsidence.", bold=True)
    y = L(p, y, "3. WATER below the surface backing up through sewers or drains, or sump", bold=True)
    y = L(p, y, "   pump overflow (unless Water Backup endorsement is purchased).", x=60)
    y = L(p, y, "4. NEGLECT - failure to use reasonable means to save and preserve property.", bold=True)
    y = L(p, y, "5. WEAR AND TEAR, marring, deterioration, mold, rot, rust, mechanical")
    y = L(p, y, "   breakdown, latent defect, smog, or settling.", x=60)
    y = L(p, y, "6. INSECTS, vermin, rodents, birds, or domestic animals.")
    y = L(p, y, "7. ORDINANCE OR LAW requiring repair/rebuild to current building code")
    y = L(p, y, "   (the increased cost is not covered).", x=60)
    y = L(p, y, "8. BUSINESS pursuits and property used in a business conducted on premises,")
    y = L(p, y, "   except as specifically provided.", x=60)
    y = L(p, y, "9. INTENTIONAL LOSS by an insured.", bold=True)
    y += 14
    y = H(p, y, "Note: Anti-Concurrent Causation")
    y = L(p, y, "Where an excluded peril (e.g., flood) acts together with a covered peril")
    y = L(p, y, "(e.g., wind), the entire loss may be excluded.")

    doc.save(path); doc.close()
    return path


def main():
    ap = argparse.ArgumentParser(description="Generate a synthetic sample policy PDF.")
    ap.add_argument("out", nargs="?", default="sample_policy.pdf")
    args = ap.parse_args()
    try:
        path = build(args.out)
    except ImportError:
        print("PyMuPDF required: pip install pymupdf", file=sys.stderr)
        sys.exit(2)
    print(f"Wrote {path} (synthetic — fictitious data only)")


if __name__ == "__main__":
    main()
