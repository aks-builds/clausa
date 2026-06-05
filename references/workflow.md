# Workflow — the authoritative pipeline

Follow these steps in order for every document. Skip a step only if it does not
apply to the policy type, and say why.

## Step 0 — Intake & safety

1. Identify what you received: a single policy, a quote, a declarations page
   only, an Evidence of Coverage, or multiple documents (→ comparison mode).
2. If a PDF: run `scripts/extract_policy.py`. Handle three cases:
   - **Text PDF** → proceed.
   - **Scanned/image PDF** (script reports near-zero text) → tell the user it's
     image-only and ask them to either paste key pages or supply an OCR'd copy.
     Do NOT guess contents.
   - **Encrypted PDF** → ask for the password, pass via `--password`.
3. Run `scripts/redact_pii.py` on extracted text before any logging/storage.
4. Tell the user, plainly: "I don't keep your document after this session, and
   I mask personal identifiers (SSN, policy number, etc.) in everything I show."

## Step 1 — Classify

Determine and state:
- Policy type (auto / home / renters / health / life / business / umbrella / other).
- Form/edition if present (e.g., HO-3, HO-5, ISO CG 00 01, term vs whole life).
- Valuation basis: **Replacement Cost (RCV)** vs **Actual Cash Value (ACV)** —
  this single distinction changes payout dramatically; always surface it.
- For health: HMO / PPO / EPO / POS, and whether out-of-network is covered.
- Term dates and whether the document is current.

## Step 2 — Extract (structured)

Populate the structure in `assets/schema.json`. For every coverage capture:
limit (per-person / per-occurrence / aggregate as applicable), sublimits,
deductible(s), premium contribution if itemized, and the source location.
Capture all **exclusions**, **conditions**, **endorsements/riders**, and
**special deductibles** (e.g., wind/hail %, hurricane, named-storm).

Mark anything ambiguous or missing as `confidence: low` and never fill with a
default value.

## Step 3 — Decode

Translate each extracted item into one plain sentence a non-expert understands,
using `coverage-frameworks.md` (what each coverage is) and
`exclusions-glossary.md` (what each exclusion really means). Replace jargon:
- "subrogation" → "your insurer can chase the at-fault party to recover money"
- "coinsurance" (property) → "if you under-insure the building, claims are
  penalized proportionally"
- "coinsurance" (health) → "the % of the bill you pay after the deductible"
- "loss settlement / ACV" → "they subtract depreciation; you get the used value"

## Step 4 — Gap analysis

Apply `gap-analysis.md`. For each gap, output:
- **What's missing / too low** + the **benchmark** (labeled as a rule of thumb).
- **Why it matters** — the concrete scenario where it bites.
- **Severity**: 🔴 high / 🟠 medium / 🟡 low.
Also flag **over-insurance / redundant coverage** (💸) — paying twice, riders
that duplicate base coverage, limits far above benchmark.

## Step 5 — Risk flags

- `red-flags.md` — predatory or unusual clauses (huge deductibles, anti-concurrent
  causation, market-value caps, claims-made traps, big exclusion endorsements).
- `claim-gotchas.md` — conditions that quietly reduce or void payouts (notice
  windows, maintenance exclusions, vacancy clauses, business-use exclusions,
  prior-authorization, named-driver exclusions).

## Step 6 — Questions for the agent

Generate 5–10 specific, document-aware questions from `questions-to-ask.md`.
They must reference the user's actual numbers ("Your dwelling limit is $X — is
that full replacement cost or capped?"), not generic ones.

## Step 7 — Deliver

Use the output contract in `SKILL.md`. Default to clean Markdown. Offer the
printable HTML report (`assets/report_template.html`) if the user wants
something to save or share. Always end with the disclaimer below.

---

## Required disclaimer (use verbatim)

> **This is an educational explanation of your document, not insurance, legal,
> or financial advice.** Coverage rules, limits, and benchmarks vary by state,
> insurer, and your personal situation. I may misread a document or miss
> something. Before you change, cancel, or rely on any coverage, confirm the
> details with your policy documents and a licensed insurance professional.
