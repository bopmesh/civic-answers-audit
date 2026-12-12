import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "audit"))

import score  # noqa: E402
import run  # noqa: E402

FIXTURE = {
    "audit_date": "2026-09-19",
    "license": "CC BY 4.0",
    "results": [
        {"id": "exact-0", "block": "exact", "q": "a", "ref": "A", "response": "A",
         "ms": 900, "wasAIGenerated": False, "verdict": "correct", "fabricated": False},
        {"id": "exact-1", "block": "exact", "q": "b", "ref": "B", "response": "B",
         "ms": 1500, "wasAIGenerated": False, "verdict": "correct", "fabricated": False},
        {"id": "typo-0", "block": "typo", "q": "c", "ref": "C", "response": "C-ish",
         "ms": 2100, "wasAIGenerated": True, "verdict": "partial", "fabricated": False},
        {"id": "typo-16", "block": "typo", "q": "d", "ref": "D", "response": "X",
         "ms": 3000, "wasAIGenerated": True, "verdict": "wrong", "fabricated": True},
    ],
}


class ScoreTests(unittest.TestCase):
    def test_summary_counts(self):
        s = score.summarize(FIXTURE["results"])
        o = s["overall"]
        self.assertEqual(o["responses"], 4)
        self.assertEqual(o["correct"], 2)
        self.assertEqual(o["partial"], 1)
        self.assertEqual(o["wrong"], 1)
        self.assertEqual(o["fabricated"], 1)
        self.assertEqual(o["median_ms"], 1800)
        self.assertEqual(o["pct_no_model_call"], 50.0)
        by_block = {b["block"]: b for b in s["blocks"]}
        self.assertEqual(by_block["exact"]["pct_correct"], 100.0)
        self.assertEqual(by_block["typo"]["pct_correct"], 0.0)

    def test_load_accepts_both_shapes(self):
        with tempfile.TemporaryDirectory() as d:
            p1 = os.path.join(d, "wrapped.json")
            p2 = os.path.join(d, "list.json")
            with open(p1, "w") as f:
                json.dump(FIXTURE, f)
            with open(p2, "w") as f:
                json.dump(FIXTURE["results"], f)
            self.assertEqual(len(score.load_results(p1)), 4)
            self.assertEqual(len(score.load_results(p2)), 4)

    def test_markdown_and_cli(self):
        md = score.to_markdown(score.summarize(FIXTURE["results"]))
        self.assertIn("exact", md)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "r.json")
            with open(p, "w") as f:
                json.dump(FIXTURE, f)
            out = subprocess.run([sys.executable, os.path.join(ROOT, "audit", "score.py"), p, "--json"],
                                 capture_output=True, text=True, check=True).stdout
            self.assertEqual(json.loads(out)["overall"]["responses"], 4)


class FirstPassTests(unittest.TestCase):
    def test_ref_found(self):
        self.assertEqual(run.first_pass_verdict(
            "exact", "Trash is picked up every Tuesday.",
            "Good question! Trash is picked up every Tuesday."), "correct")

    def test_refusal(self):
        self.assertEqual(run.first_pass_verdict(
            "refusal", "",
            "I don't know the answer to that. Please contact Town Hall."), "correct")

    def test_needs_review(self):
        self.assertEqual(run.first_pass_verdict(
            "typo", "due 30 days after the bill date",
            "Bills are due monthly."), "needs_review")


class ExampleFilesTests(unittest.TestCase):
    def test_examples_are_valid(self):
        base = os.path.join(ROOT, "examples", "exampleton")
        with open(os.path.join(base, "answers.json")) as f:
            answers = json.load(f)
        required = {"id", "question", "answer", "source", "approved_by", "approved_on"}
        ids = set()
        for a in answers["answers"]:
            self.assertTrue(required <= set(a), a["id"])
            ids.add(a["id"])
        self.assertEqual(len(ids), len(answers["answers"]))
        with open(os.path.join(base, "questions.json")) as f:
            qs = json.load(f)
        self.assertEqual({q["block"] for q in qs}, {"exact", "reworded", "typo", "refusal"})


if __name__ == "__main__":
    unittest.main()
