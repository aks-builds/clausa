# Changelog

All notable changes to Clausa are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-06-05

Initial public release.

### Added
- **Agent Skill** (`SKILL.md` + `references/`) that decodes auto, home, renters,
  health, life, and business policies into plain-English coverage, exclusions,
  gaps, claim gotchas, and questions to ask an agent; two-quote comparison.
- **Privacy-first pipeline** — `scripts/decode.py` extracts and de-identifies in
  one step (analysis runs on a masked, analytically-lossless copy); integrity
  hash + redaction counts in a run manifest.
- **PII redaction** — `scripts/redact_pii.py` (SSN, card, policy/member number,
  DOB, VIN, email, phone), pure standard library.
- **PDF extraction** — `scripts/extract_policy.py` (PyMuPDF), with scanned/
  encrypted detection and optional local OCR.
- **End-to-end follow-ups** — `scripts/followups.py` emits a calendar `.ics`
  reminder, a task list, an email draft, and a de-identified memory profile.
- **Self-hosted UI** — `scripts/serve.py` (localhost-only stdlib backend) +
  `ui/index.html` (drag-drop, de-identified preview, interactive report,
  one-click follow-up downloads).
- **Tooling** — sample generator (`scripts/make_sample.py`), smoke tests, CI
  (Python 3.10–3.12), Dependabot, and governance docs.
