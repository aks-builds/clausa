#!/usr/bin/env python3
"""
serve.py — Optional self-hosted UI backend for Clausa (insurance policy decoder).

A tiny, dependency-light local server (Python stdlib only, except PyMuPDF for
extraction) that powers ui/index.html. Local-first by design:

  * binds to 127.0.0.1 — not reachable from the network
  * the only outbound call is to the LOCAL model endpoint YOU configure
    (Ollama / vLLM / llama.cpp / any OpenAI-compatible URL)
  * extraction + de-identification happen here; the browser and the model only
    ever receive the masked text

Run:
    python scripts/serve.py            # http://127.0.0.1:8765
    python scripts/serve.py --port 9000

Endpoints (same-origin, called by the UI):
    GET  /                -> the UI
    POST /api/decode      -> {filename, data_b64, password?} -> {redacted_text, manifest}
    POST /api/analyze     -> {redacted_text, llm:{url,model,api_key}} -> decoded JSON
    POST /api/followups   -> {decoded, reminder_days?} -> {ics, tasks, email, profile}
"""
import argparse
import base64
import hashlib
import json
import os
import sys
import tempfile
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract_policy import extract                                   # noqa: E402
from redact_pii import redact                                        # noqa: E402
from followups import make_ics, make_tasks, make_email, make_profile  # noqa: E402

UI_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ui")

# Compact analysis instruction for the standalone UI. (Inside the workspace the
# full references/ library is used; this is a self-contained convenience prompt.)
SYSTEM_PROMPT = """You are an expert insurance policy analyst. You receive the
DE-IDENTIFIED text of an insurance policy or quote (personal identifiers already
masked). Analyze it and return ONLY a JSON object, no prose, with this shape:

{
  "meta": {"policy_type": "", "form": null, "insurer": null, "term_start": null,
           "term_end": null, "total_premium": null, "valuation_basis": null,
           "network_type": null},
  "coverages": [{"name":"", "limit":"", "deductible":null, "plain_english":"",
                 "source":"", "confidence":"high|medium|low"}],
  "exclusions": [{"name":"", "scenario_removed":"", "how_to_close":null, "source":""}],
  "gaps": [{"issue":"", "benchmark":"", "why_it_matters":"",
            "severity":"high|medium|low", "kind":"under_insured|over_insured|missing|redundant"}],
  "claim_gotchas": [{"condition":"", "defuse_action":""}],
  "questions_for_agent": [""]
}

Rules: never invent facts not in the text (use null / "Not found"); cite the
source location for each coverage; benchmarks are rules of thumb. This is
educational analysis, not advice. Return valid JSON only."""


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def parse_json_loose(text):
    """Extract a JSON object from a model reply that may include code fences."""
    t = text.strip()
    if t.startswith("```"):
        t = t.split("```", 2)[1]
        if t.lstrip().startswith("json"):
            t = t.lstrip()[4:]
    start, end = t.find("{"), t.rfind("}")
    if start != -1 and end != -1:
        t = t[start:end + 1]
    return json.loads(t)


def call_llm(redacted_text, llm):
    url = llm.get("url") or "http://localhost:11434/v1/chat/completions"
    model = llm.get("model") or "llama3.1"
    payload = {
        "model": model,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": redacted_text[:120000]},
        ],
        "response_format": {"type": "json_object"},
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if llm.get("api_key"):
        req.add_header("Authorization", f"Bearer {llm['api_key']}")
    with urllib.request.urlopen(req, timeout=300) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    content = body["choices"][0]["message"]["content"]
    return parse_json_loose(content)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):  # quieter console
        pass

    def _send(self, code, obj, ctype="application/json"):
        if ctype == "application/json":
            data = json.dumps(obj).encode("utf-8")
        else:
            data = obj if isinstance(obj, bytes) else obj.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            path = os.path.join(UI_DIR, "index.html")
            if os.path.isfile(path):
                with open(path, "rb") as f:
                    return self._send(200, f.read(), "text/html; charset=utf-8")
            return self._send(404, {"error": "ui/index.html not found"})
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        try:
            if self.path == "/api/decode":
                return self._decode()
            if self.path == "/api/analyze":
                return self._analyze()
            if self.path == "/api/followups":
                return self._followups()
            return self._send(404, {"error": "unknown endpoint"})
        except Exception as e:
            return self._send(500, {"error": str(e)})

    def _decode(self):
        b = self._body()
        raw = base64.b64decode(b["data_b64"])
        fd, tmp = tempfile.mkstemp(suffix=".pdf")
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(raw)
            meta, pages = extract(tmp, b.get("password"), 0, bool(b.get("ocr")))
        finally:
            os.remove(tmp)  # never retain the source
        if meta["likely_scanned"]:
            return self._send(200, {"scanned": True, "manifest": meta,
                                    "message": "Scanned PDF — enable OCR or paste text."})
        full = "\n".join(p["text"] for p in pages)
        redacted, counts = redact(full)
        manifest = {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source_file": b.get("filename", meta["file"]),
            "source_sha256": sha256_bytes(raw),
            "page_count": meta["page_count"],
            "ocr_used": meta["ocr_used"],
            "redaction_counts": counts,
            "privacy_mode": "redacted (analysis runs on de-identified text)",
            "retention": "none",
        }
        return self._send(200, {"scanned": False, "redacted_text": redacted, "manifest": manifest})

    def _analyze(self):
        b = self._body()
        decoded = call_llm(b["redacted_text"], b.get("llm", {}))
        return self._send(200, {"decoded": decoded})

    def _followups(self):
        b = self._body()
        d = b["decoded"]
        days = int(b.get("reminder_days", 30))
        meta = d.get("meta", {})
        gaps = d.get("gaps", []) or []
        qs = d.get("questions_for_agent", []) or []
        return self._send(200, {
            "ics": make_ics(meta, gaps, days) or "",
            "tasks": make_tasks(meta, gaps, qs, days),
            "email": make_email(meta, qs) if qs else "",
            "profile": make_profile(meta, gaps),
        })


def main():
    ap = argparse.ArgumentParser(description="Self-hosted UI backend for the decoder.")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1")
    args = ap.parse_args()
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Clausa UI  ->  http://{args.host}:{args.port}")
    print("Local-first: bound to localhost; only outbound call is your local model.")
    print("Ctrl+C to stop.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped.")


if __name__ == "__main__":
    main()
