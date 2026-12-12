#!/usr/bin/env python3
"""Download Impact AI's published September 19, 2026 audit (CC BY 4.0).

Saves it to data/impact-ai-audit-2026-09-19.json and prints its summary.
"""
import json
import os
import sys
import urllib.request

URL = "https://chatbot.impactaiinc.com/benchmark/questions.json"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "impact-ai-audit-2026-09-19.json")


def main():
    with urllib.request.urlopen(URL, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(data.get('results', []))} results to {os.path.normpath(OUT)}")
    sys.path.insert(0, os.path.join(HERE, "..", "audit"))
    import score
    print(score.to_markdown(score.summarize(data.get("results", []))))


if __name__ == "__main__":
    main()
