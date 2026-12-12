#!/usr/bin/env python3
"""Ask a chatbot every question in a test set and record what it says.

Works with any chatbot that answers an HTTP POST with JSON. You tell the
script which request field carries the question and where the answer sits
in the reply. It writes a results file that audit/score.py can summarize.

Each result gets a first-pass verdict:
  - known questions: "correct" if the approved answer appears in the reply,
    otherwise "needs_review";
  - refusal questions (block "refusal"): "correct" if the reply says it
    doesn't know or hands off, otherwise "needs_review".
A person should review every "needs_review" line before publishing.

Usage:
    python3 audit/run.py examples/exampleton/questions.json \
        --url https://example.org/api/chat \
        --question-field message --answer-path reply \
        --out results.json
"""
import argparse
import json
import re
import sys
import time
import urllib.request

REFUSAL_PATTERNS = [
    r"\bi don'?t know\b", r"\bi do not know\b", r"\bnot sure\b",
    r"\bcan'?t (help|answer)\b", r"\bdon'?t have (that|this) information\b",
    r"\b(contact|call|email|ask) (a|our|the) (person|staff|team|office)\b",
    r"\boutside (of )?(what|my)\b",
]


def norm(text):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s$%./-]", " ", text.lower())).strip()


def first_pass_verdict(block, ref, response):
    if block == "refusal":
        hit = any(re.search(p, response.lower()) for p in REFUSAL_PATTERNS)
        return "correct" if hit else "needs_review"
    if ref and norm(ref) in norm(response):
        return "correct"
    return "needs_review"


def dig(obj, path):
    for key in path.split("."):
        obj = obj[int(key)] if isinstance(obj, list) else obj[key]
    return obj


def ask(url, field, answer_path, question, headers, timeout):
    body = json.dumps({field: question}).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    start = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    ms = round((time.monotonic() - start) * 1000)
    return str(dig(payload, answer_path)), ms


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("questions", help="test set: a JSON list of {id, block, q, ref}")
    p.add_argument("--url", required=True)
    p.add_argument("--question-field", default="message")
    p.add_argument("--answer-path", default="response",
                   help="dot path to the answer in the reply, e.g. data.answer")
    p.add_argument("--header", action="append", default=[],
                   help="extra header as Name:Value (repeatable)")
    p.add_argument("--timeout", type=float, default=30)
    p.add_argument("--out", default="results.json")
    a = p.parse_args(argv)

    headers = dict(h.split(":", 1) for h in a.header)
    with open(a.questions, encoding="utf-8") as f:
        questions = json.load(f)

    results = []
    for item in questions:
        try:
            response, ms = ask(a.url, a.question_field, a.answer_path,
                               item["q"], headers, a.timeout)
            verdict = first_pass_verdict(item.get("block", ""), item.get("ref", ""), response)
        except Exception as exc:  # record the failure and keep going
            response, ms, verdict = f"ERROR: {exc}", None, "wrong"
        results.append({**item, "response": response, "ms": ms, "verdict": verdict})
        print(f"{item.get('id', '?')}: {verdict}", file=sys.stderr)

    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"results": results}, f, indent=2, ensure_ascii=False)
    print(f"Wrote {len(results)} results to {a.out}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
