# Contributing to Clausa

Thanks for your interest! Clausa aims to make insurance coverage legible to
ordinary people, privately. Contributions of all kinds are welcome — domain
knowledge (coverage rules, exclusions, benchmarks), code, docs, and tests.

## Ground rules

- Be respectful (see the implicit Contributor Covenant — civility expected).
- **Never commit real personal data or real policy documents.** Use the synthetic
  generator (`scripts/make_sample.py`) for fixtures.
- Keep the project's posture intact: **local-first, de-identified, educational
  (not advice)**. Changes that weaken PII handling or remove the disclaimer will
  not be merged.

## Dev setup

```bash
git clone https://github.com/aks-builds/clausa.git
cd clausa
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt pytest
pytest -q
```

## Making a change

1. **Fork** and create a branch: `git checkout -b feat/short-description`.
2. Make your change. Keep functions small; match the existing style (PEP 8 /
   stdlib-first; scripts stay dependency-light).
3. **Add or update tests** in `tests/` and make sure `pytest -q` passes.
4. Update docs (`README.md` / `HOW-TO-RUN.md` / `references/`) if behavior changes.
5. Use clear commit messages — [Conventional Commits](https://www.conventionalcommits.org)
   preferred (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).
6. **Sign off** your commits (Developer Certificate of Origin):
   ```bash
   git commit -s -m "feat: add umbrella underlying-limit check"
   ```
7. Open a PR against `main`. CI must be green; a CODEOWNER review is required
   (see [.github/CODEOWNERS](./.github/CODEOWNERS)).

## What makes a great domain PR

The `references/` files are the heart of Clausa. Strong additions:
- cite how a coverage/exclusion actually behaves at claim time,
- give a concrete real-world scenario,
- label benchmarks as rules-of-thumb (they vary by state/insurer),
- avoid anything that reads as personalized financial/insurance advice.

## Reporting bugs / ideas

Use the issue templates. For anything security- or privacy-sensitive, follow
[SECURITY.md](./SECURITY.md) instead of opening a public issue.

By contributing, you agree your contributions are licensed under the
[MIT License](./LICENSE.md).
