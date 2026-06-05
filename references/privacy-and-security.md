# Privacy & security posture

Insurance documents are among the most sensitive a person owns (SSN, DOB, VIN,
financials, health). This skill is built to run **local-first** and to never put
personal identifiers in front of a model that doesn't need them.

## The core guarantee: analysis runs on a de-identified copy

Coverage limits, deductibles, premiums, and exclusions are **not** PII. So the
decoder analyzes a **redacted** copy of the document and loses nothing:

```
PDF ──extract──► full text ──redact (mask PII)──► de-identified text ──► MODEL
                                    │
                                    └─ SSN, policy#, DOB, VIN, card, email, phone
                                       are masked BEFORE the model sees anything
```

`scripts/decode.py` enforces this: its stdout — the text the model consumes — is
always the masked copy. The raw text is only written to disk if the user
explicitly passes `--keep-full`.

## Local-first execution

- Runs fully offline against a **local model** (vLLM / llama.cpp / Ollama). No
  data leaves the machine.
- If the user chooses a **remote** model/API, the de-identification above already
  applies — the API still only receives masked text. Tell the user which mode
  they're in and what leaves the device (masked coverage text only).
- All bundled scripts are **network-free** by design.

## "No trojan" — declared, least-privilege tools

The skill declares its tools in `SKILL.md` frontmatter (`allowed-tools`) and
deliberately **omits any web/network tool**. It uses only:
`Read` (its own references), `Bash` (to run its own bundled Python), and `Write`
(to produce the report/follow-ups). It cannot fetch URLs or call out. If a host
enforces `allowed-tools`, attempted exfiltration simply isn't possible.

## Data lifecycle

1. **Ingest** — file read locally; `decode.py` records a SHA-256 of the source in
   `manifest.json` for integrity/provenance.
2. **Process** — de-identify; analyze the masked text.
3. **Persist (optional)** — only a **de-identified profile** (`profile.json`)
   goes to local memory — coverage facts, gaps, renewal date; never identifiers.
4. **Delete** — artifacts in the workdir are the caller's to remove after use;
   the manifest states retention = none. Tell the user where the files are so
   they can shred them.

## Stability / robustness guards

- File-size cap (60 MB) and page cap (400) in the extractor.
- Encrypted PDFs handled via `--password`; scanned PDFs detected and routed to
  local OCR (`--ocr`, tesseract) or a paste fallback — never guessed.
- Missing fields are reported as missing; defaults are never substituted.
- Integrity hash + UTC timestamp in every run manifest for auditability.

## What to tell the user (say this plainly)

> "I analyze a copy of your policy with your personal IDs (SSN, policy number,
> DOB, VIN) masked out — they never reach the model. With a local model nothing
> leaves your machine at all. I keep only a de-identified summary if you want
> renewal reminders; your document isn't retained. This is educational analysis,
> not advice."
