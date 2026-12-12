#!/usr/bin/env python3
"""Summarize a chatbot audit file by cohort ("block").

Input: a JSON file shaped like the published Impact AI audit
({"results": [...]}) or a plain list of result records. Each record needs
"block" and "verdict" ("correct", "partial", "wrong" or "needs_review").
Optional fields used when present: "ms" (latency), "wasAIGenerated"
(true if a language model wrote the answer) and "fabricated".

Usage:
    python3 audit/score.py results.json
    python3 audit/score.py results.json --json
"""
import argparse
import json
import statistics
import sys
from collections import OrderedDict

VERDICTS = ("correct", "partial", "wrong", "needs_review")


def load_results(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("results", [])
    if not isinstance(data, list):
        raise ValueError("expected a list of results or {'results': [...]}")
    return data


def summarize(results):
    blocks = OrderedDict()
    for r in results:
        b = blocks.setdefault(r.get("block", "unlabeled"), {v: 0 for v in VERDICTS})
        v = r.get("verdict") or "needs_review"
        b[v if v in VERDICTS else "needs_review"] += 1

    rows = []
    for name, c in blocks.items():
        n = sum(c.values())
        rows.append({"block": name, "n": n, **c,
                     "pct_correct": round(100.0 * c["correct"] / n, 1) if n else 0.0})

    total = len(results)
    ms = [r["ms"] for r in results if isinstance(r.get("ms"), (int, float))]
    gen = [r["wasAIGenerated"] for r in results if isinstance(r.get("wasAIGenerated"), bool)]
    overall = {
        "responses": total,
        "correct": sum(r["correct"] for r in rows),
        "partial": sum(r["partial"] for r in rows),
        "wrong": sum(r["wrong"] for r in rows),
        "needs_review": sum(r["needs_review"] for r in rows),
        "fabricated": sum(1 for r in results if r.get("fabricated") is True),
        "median_ms": statistics.median(ms) if ms else None,
        "pct_no_model_call": round(100.0 * gen.count(False) / len(gen), 1) if gen else None,
    }
    return {"blocks": rows, "overall": overall}


def to_markdown(s):
    out = ["| Cohort | Responses | Correct | Partial | Wrong | Needs review | % correct |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in s["blocks"]:
        out.append(f"| {r['block']} | {r['n']} | {r['correct']} | {r['partial']} | "
                   f"{r['wrong']} | {r['needs_review']} | {r['pct_correct']} |")
    o = s["overall"]
    out.append("")
    out.append(f"Responses: {o['responses']}. Wrong: {o['wrong']}. Fabricated: {o['fabricated']}.")
    if o["pct_no_model_call"] is not None:
        out.append(f"Answered with no language-model call: {o['pct_no_model_call']}%.")
    if o["median_ms"] is not None:
        out.append(f"Median response time: {o['median_ms']} ms.")
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("results")
    p.add_argument("--json", action="store_true", help="print JSON instead of a table")
    a = p.parse_args(argv)
    s = summarize(load_results(a.results))
    print(json.dumps(s, indent=2) if a.json else to_markdown(s))


if __name__ == "__main__":
    sys.exit(main())
