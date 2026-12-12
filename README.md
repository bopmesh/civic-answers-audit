# Civic Answers audit

Tools and data for checking whether a public-service assistant gives residents correct answers, and says "I don't know" when it should.

The idea is **verified-first**: the assistant answers from a list of answers that staff wrote and approved, and only falls back to a language model, or to "please contact staff", when no approved answer fits. This repository is the audit side of that idea: a way to test any assistant against approved answers and count what it gets right, partly right, wrong or made up.

## What's here

| Folder | What it holds |
| --- | --- |
| `audit/run.py` | Sends a set of test questions to any chatbot that has an HTTP endpoint and saves the replies. |
| `audit/score.py` | Scores a results file and prints a table by cohort (exact wording, reworded, typos, refusals). |
| `spec/ANSWER_FORMAT.md` | A plain JSON format for approved answers, with source and approver on every answer. |
| `examples/exampleton/` | A made-up town: six approved answers and eleven test questions. |
| `data/` | Notes on the published Impact AI audit and a script to download it. |
| `tests/` | Tests for the scorer. |

## Published audit results (September 19, 2026)

Impact AI audited its own verified-first assistant on 158 recorded responses:

- **Errors:** 2 on manual review.
- **No model call:** about 80% of answers came straight from approved answers.
- **Median response time:** 1.5 seconds.
- **Correct by cohort:** exact wording 100%, reworded 100%, typos 82%, pricing 88%, out-of-scope refusal 95%.

Full results, with every question, reply and verdict, are published under CC BY 4.0 at https://chatbot.impactaiinc.com/benchmark/questions.json. Download and summarize them with:

```
python3 scripts/fetch_published_audit.py
```

## Run an audit

Needs Python 3.9 or later and nothing else.

```
python3 audit/run.py examples/exampleton/questions.json \
  --url https://your-assistant.example/api/ask \
  --question-field question \
  --answer-path answer \
  --out results.json

python3 audit/score.py results.json
```

`run.py` gives each reply a first-pass verdict: `correct` when the approved answer appears in the reply, or when a refusal question gets a clear "I don't know". Everything else is marked `needs_review` for a person to check. Edit the verdicts in `results.json`, then score again.

## What is not here

This repository holds the test method, test data and published results only. Impact AI's answer engine, matching thresholds, routing rules, prompts, models, tuning and research notes are not part of it and are not covered by its licenses.

## Licenses

- Code: Apache License 2.0 (`LICENSE`).
- Data: CC BY 4.0 (`LICENSE-DATA.md`).

Copyright 2026 Impact AI Inc.
