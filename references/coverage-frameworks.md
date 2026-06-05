# Coverage frameworks — what each coverage actually is

Per policy type: the standard coverages, how limits are written, and the
plain-English meaning. Use this to decode Step 3.

---

## AUTO

| Coverage | How it's written | Plain English |
|---|---|---|
| Bodily Injury Liability (BI) | per-person / per-accident (e.g. 100/300) | Pays others' injuries when you're at fault, up to $X per person / $Y total |
| Property Damage Liability (PD) | single limit (e.g. /100) | Pays for the other car/property you damage |
| Uninsured/Underinsured Motorist (UM/UIM) | per-person/accident | Pays YOUR injuries when the at-fault driver has no/too little insurance |
| Collision | deductible | Repairs your car after a crash, minus deductible |
| Comprehensive ("Other than collision") | deductible | Theft, fire, flood, hail, animal strikes |
| Medical Payments (MedPay) / PIP | per-person | Your/passengers' medical bills regardless of fault (PIP also lost wages) |
| Rental Reimbursement | per-day / max | Rental car while yours is repaired |
| Roadside / Towing | per-event | Towing, lockout, jump-start |

Notes: liability is often shown as a stacked triple (e.g. **100/300/100**). State
minimums are typically far lower (e.g. 25/50/25). Gap-rich areas: low UM/UIM,
no MedPay/PIP, ACV-only on an older car (collision/comp may not be worth it).

---

## HOMEOWNERS (HO-3 is the common form; HO-5 is broader; HO-8 for older homes)

| Coverage | Typical sizing | Plain English |
|---|---|---|
| A — Dwelling | Replacement cost of the structure | Rebuilds your house |
| B — Other Structures | ~10% of A | Detached garage, fence, shed |
| C — Personal Property | ~50–70% of A | Your belongings (often ACV unless RCV endorsed) |
| D — Loss of Use / ALE | ~20–30% of A | Hotel/rent while home is uninhabitable |
| E — Personal Liability | $100k–$500k | Someone hurt on your property / you're sued |
| F — Medical Payments | $1k–$5k | Minor guest injuries, no-fault |

Critical modifiers to surface:
- **RCV vs ACV** on dwelling AND on contents (separate settings).
- **Extended / Guaranteed Replacement Cost** endorsement (pays above Coverage A
  if rebuild costs exceed the limit) — its presence/absence is a major gap.
- **Separate deductibles**: wind/hail, hurricane, named-storm — often a
  *percentage* of dwelling value, not a flat dollar amount.
- **Sublimits**: jewelry/watches, firearms, cash, business property, electronics
  are usually capped low (e.g., $1,500 jewelry) unless **scheduled**.
- **NOT included** by default: flood (needs NFIP/private flood), earthquake,
  sewer/water backup, ordinance-or-law (code upgrades), mold (often capped).

---

## RENTERS (HO-4)

| Coverage | Plain English |
|---|---|
| Personal Property | Your stuff (ACV vs RCV matters) |
| Loss of Use | Living costs if the unit is uninhabitable |
| Personal Liability | You're sued / you cause damage |
| Medical Payments | Minor guest injuries |

The building itself is the landlord's. Common gaps: ACV contents, low liability,
sublimits on electronics, no replacement-cost endorsement.

---

## HEALTH

Key terms to extract and explain:
- **Premium** — monthly cost regardless of use.
- **Deductible** — what you pay before the plan starts sharing.
- **Coinsurance** — your % after deductible (e.g., plan pays 80%, you pay 20%).
- **Copay** — flat fee per visit/script.
- **Out-of-Pocket Maximum (MOOP)** — the annual cap on your spending; the single
  most important number for catastrophic protection.
- **Network type** — HMO (in-network only, referrals), PPO (out-of-network at
  higher cost, no referral), EPO (in-network only, no referral), POS (hybrid).
- **In- vs out-of-network** — separate deductibles/MOOPs; out-of-network may be
  uncapped (balance billing).
- **Formulary tiers** — drug cost tiers; specialty drugs can be coinsurance-based.
- **Prior authorization / referrals** — services that need pre-approval.

Gap-rich areas: out-of-network not covered, separate high OON MOOP, prescription
not counting toward deductible, narrow network excluding the user's doctors.

---

## LIFE

- **Term** — coverage for N years, no cash value, cheapest per dollar of benefit.
- **Whole / Universal** — permanent, builds cash value, far costlier; surface the
  guaranteed vs illustrated (non-guaranteed) values separately.
- Extract: **death benefit**, premium, term length, cash value (if any),
  **riders** (accelerated death benefit, waiver of premium, term conversion,
  child rider, accidental death).
- Watch: contestability period (first ~2 years), suicide clause, premium that
  jumps after a level period, universal life that can lapse if cash value
  drains. Coverage "need" is computed in `gap-analysis.md` (DIME method).

---

## BUSINESS

| Coverage | Plain English |
|---|---|
| General Liability (CGL) | Third-party bodily injury / property damage; per-occurrence + aggregate |
| Commercial Property | Your building/contents/inventory; watch the **coinsurance clause** |
| Business Income / Interruption | Lost income while shut down; check the waiting period & period of restoration |
| Professional Liability / E&O | Mistakes in your professional services |
| Workers' Compensation | Employee injuries (often legally required) |
| Commercial Auto | Vehicles used for business |
| Cyber | Breach response, liability, ransomware |
| Umbrella / Excess | Extra liability on top of the above |

Crucial business-policy traps:
- **Occurrence vs claims-made** (esp. E&O/professional): claims-made only covers
  claims filed while the policy is active — dropping it without **tail coverage**
  leaves you exposed. Flag this loudly.
- **Property coinsurance clause** — insure to the required % (often 80–100% of
  value) or claims are penalized.
- **Aggregate limits** — the total annual cap can be exhausted by earlier claims.

---

## UMBRELLA / EXCESS

Sits on top of auto/home/business liability after the underlying limit is
exhausted. Requires **minimum underlying limits** (e.g., 250/500 auto, $300k
home) — if the underlying is below that, the umbrella may not respond. Always
check the underlying-limit requirement against the user's other policies.
