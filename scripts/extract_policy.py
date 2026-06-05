#!/usr/bin/env python3
"""
extract_policy.py — Extract text from an insurance policy PDF.

Robust against the three cases the decoder must distinguish:
  * text PDF      -> per-page text
  * scanned PDF   -> detected; OCR'd locally if --ocr and tesseract is present
  * encrypted PDF -> decrypted with --password, else reported as locked

Stability guards: max file size, max page count, clean exit codes.
Exposes extract() so decode.py can orchestrate without a subprocess.

Usage:
    python extract_policy.py policy.pdf
    python extract_policy.py policy.pdf --password "secret" --ocr --json out.json

Dependencies: PyMuPDF (pip install pymupdf). OCR (optional): pytesseract + Pillow
+ the tesseract binary. Everything runs locally; no network calls.
"""
import argparse
import json
import os
import sys

MIN_CHARS_PER_PAGE = 100      # below this avg -> likely scanned/image-only
MAX_FILE_MB = 60              # refuse absurdly large files (stability)
MAX_PAGES_HARD = 400          # cap runaway page counts


def eprint(*a):
    print(*a, file=sys.stderr)


def _ocr_page(page):
    """OCR a single page locally. Returns text or raises ImportError if OCR
    tooling is unavailable."""
    import pytesseract            # noqa: F401  (raises ImportError if missing)
    from PIL import Image
    pix = page.get_pixmap(dpi=300)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    return pytesseract.image_to_string(img)


def extract(path, password=None, max_pages=0, ocr=False):
    """Return (meta:dict, pages:list[{page,chars,text}]). Raises on hard errors."""
    import fitz  # PyMuPDF

    size_mb = os.path.getsize(path) / 1e6
    if size_mb > MAX_FILE_MB:
        raise ValueError(f"file is {size_mb:.1f} MB (limit {MAX_FILE_MB} MB)")

    doc = fitz.open(path)
    if doc.needs_pass:
        if not password:
            raise PermissionError("PDF is encrypted; supply --password")
        if not doc.authenticate(password):
            raise PermissionError("wrong PDF password")

    n = doc.page_count
    limit = max_pages if max_pages else n
    limit = min(limit, MAX_PAGES_HARD)

    pages, total = [], 0
    for i in range(limit):
        text = doc.load_page(i).get_text("text") or ""
        total += len(text.strip())
        pages.append({"page": i + 1, "chars": len(text.strip()), "text": text})

    avg = total / max(limit, 1)
    scanned = avg < MIN_CHARS_PER_PAGE
    ocr_used = False

    if scanned and ocr:
        try:
            total = 0
            for i, p in enumerate(pages):
                t = _ocr_page(doc.load_page(i))
                p["text"], p["chars"] = t, len(t.strip())
                total += len(t.strip())
            avg = total / max(limit, 1)
            scanned = avg < MIN_CHARS_PER_PAGE
            ocr_used = True
        except ImportError:
            eprint("OCR requested but pytesseract/Pillow/tesseract not available; "
                   "leaving as scanned.")

    meta = {
        "file": os.path.basename(path),
        "size_mb": round(size_mb, 2),
        "page_count": n,
        "pages_processed": limit,
        "total_chars": total,
        "avg_chars_per_page": round(avg, 1),
        "likely_scanned": scanned,
        "ocr_used": ocr_used,
    }
    return meta, pages


def main():
    ap = argparse.ArgumentParser(description="Extract text from an insurance policy PDF.")
    ap.add_argument("pdf")
    ap.add_argument("--password", default=None)
    ap.add_argument("--json", dest="json_out", default=None)
    ap.add_argument("--max-pages", type=int, default=0)
    ap.add_argument("--ocr", action="store_true", help="OCR scanned PDFs locally")
    args = ap.parse_args()

    try:
        import fitz  # noqa: F401
    except ImportError:
        eprint("ERROR: PyMuPDF not installed. Run: pip install pymupdf")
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
        eprint("SCANNED: image-only PDF with no extractable text. Re-run with "
               "--ocr (needs tesseract), or paste key pages. Not guessing.")

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump({"meta": meta, "pages": pages}, f, ensure_ascii=False, indent=2)
        eprint(f"Wrote {args.json_out}  ({meta})")
    else:
        for p in pages:
            print(f"\n===== PAGE {p['page']} =====")
            print(p["text"])
        eprint(f"\n[meta] {json.dumps(meta)}")

    sys.exit(4 if meta["likely_scanned"] else 0)


if __name__ == "__main__":
    main()
