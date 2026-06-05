# How to run Clausa

Three ways to use it, from simplest to richest.

## Prerequisites

- **Python 3.10+**
- Install dependencies:
  ```bash
  pip install -r requirements.txt
  ```
  This installs **PyMuPDF** (PDF extraction). `redact_pii.py` and `followups.py`
  are pure standard library.
- **Optional — OCR** for scanned PDFs: install the Tesseract binary, then:
  ```bash
  pip install pytesseract Pillow
  ```
- **Optional — a local model** (for the standalone UI's analysis step): e.g.
  [Ollama](https://ollama.com) (`ollama run llama3.1`), vLLM, or llama.cpp with
  an OpenAI-compatible endpoint.

Generate a sample policy to experiment with:
```bash
python scripts/make_sample.py     # writes sample_policy.pdf (3-page HO-3 with seeded PII)
```

---

## 1. Inside an AI assistant (best analysis)

Install the repo as an Agent Skill (folder name **`clausa`**) so the full
`references/` library is available:

- **Claude Code:** copy the repo to `~/.claude/skills/clausa/` (user) or
  `.claude/skills/clausa/` (project).
- **claude.ai / API:** upload via the Skills capability.

Then say *"decode this policy"* and attach a PDF. The assistant runs the pipeline
in `SKILL.md` using the deepest domain knowledge.

---

## 2. Command line (privacy-first, scriptable)

```bash
# extract + de-identify in one step (all local). Writes masked text + manifest.
python scripts/decode.py sample_policy.pdf --workdir run
#   run/redacted_text.txt   <- de-identified text (feed to any model)
#   run/manifest.json       <- integrity hash + redaction counts

# encrypted / scanned PDFs
python scripts/decode.py policy.pdf --password "SECRET"
python scripts/decode.py scan.pdf --ocr          # needs tesseract

# after a model fills assets/schema.json -> run/decoded.json, generate follow-ups
python scripts/followups.py run/decoded.json --outdir run/followups
#   renewal.ics · tasks.json · agent_email.txt · profile.json
```

Low-level steps `decode.py` composes are also runnable standalone:
`scripts/extract_policy.py` and `scripts/redact_pii.py`.

---

## 3. Self-hosted web UI (rich frontend)

```bash
python scripts/serve.py            # http://127.0.0.1:8765
python scripts/serve.py --port 9000
```

Open the URL, then:
1. Set your **local model** endpoint (defaults to Ollama
   `http://localhost:11434/v1/chat/completions`, model `llama3.1`).
2. Drag in a policy PDF → **De-identify & preview** (see the masking count).
3. **Analyze with local model** → interactive report.
4. Download the calendar/email/task/profile follow-ups.

The server binds to `127.0.0.1` only; the sole outbound call is to the local
model you configure. If no model is reachable, steps 1–2 still work and you can
copy the masked text into your assistant's chat.

---

## Configuration

Copy `config.example.json` to `config.json` to set defaults (privacy mode, model
mode, OCR, follow-up channels). `config.json` is git-ignored.

## Run the tests

```bash
pip install pytest
pytest -q
```
