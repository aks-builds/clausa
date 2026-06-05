# Comparison mode — two (or more) quotes/policies side-by-side

Use when the user uploads multiple documents or asks "which is better?" The job
is to make a fair, apples-to-apples comparison — NOT to pick a winner for them.

## Method

1. **Confirm comparability.** Same policy type? Same term length? Same insured
   property/person? If not, say what isn't comparable and compare only what is.
2. **Normalize.** Put both into the same `assets/schema.json` structure. Align
   coverages by name even when insurers label them differently.
3. **Build the matrix.** One row per coverage/limit/deductible/exclusion, one
   column per policy. Mark where they're identical, where they differ, and where
   one has something the other lacks.
4. **Surface the non-obvious differences** — these decide value:
   - RCV vs ACV (dwelling and contents separately)
   - Deductible structure (flat vs %, separate wind/hurricane)
   - Sublimits and which valuables are scheduled
   - Endorsements present in one but not the other (water backup, extended RC,
     ordinance-or-law, rideshare, etc.)
   - Network (health) and out-of-network coverage / MOOP
   - Occurrence vs claims-made (business/E&O)
   - Defense-within-limits vs outside-limits
5. **Premium in context.** Never compare premium alone. Compute, where possible,
   "cost difference vs coverage difference": is the cheaper one cheaper because
   it covers less? Show the trade, not a verdict.
6. **Total-cost-of-a-bad-year (health/high-deductible).** Estimate annual cost in
   a low-use year (premiums only) and a high-use year (premiums + deductible +
   coinsurance up to MOOP) for each, so the user sees both ends.

## Output

- A **comparison table** (coverages as rows, policies as columns).
- A short list: **"Policy A gives you more / less than Policy B in these specific
  ways"** — neutral, factual.
- **Same gaps in both** (e.g., neither has flood) — call these out so the user
  doesn't think switching solves them.
- Tailored **questions** to resolve the remaining unknowns before they decide.
- The standard disclaimer. Do **not** say "choose A." Say "here's exactly how
  they differ — confirm the trade-offs that matter to you with a licensed agent."

## Example table shape

| Coverage / feature | Policy A | Policy B | Note |
|---|---|---|---|
| Dwelling (Cov A) | $310k (RCV) | $295k (RCV) | A higher; verify both = full rebuild cost |
| Contents settlement | RCV | ACV | A pays more on a total loss |
| Hurricane deductible | 2% ($6,200) | $2,500 flat | B cheaper out-of-pocket in a storm |
| Water backup | Included | Not included | Gap in B |
| Annual premium | $1,840 | $1,610 | B saves $230 — but note the gaps above |
