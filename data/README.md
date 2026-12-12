# Published audit data

Impact AI published a full audit of its verified-first assistant on September 19, 2026: 158 recorded responses, each with the question, the approved reference answer, the assistant's reply, the response time, whether a language model wrote the reply, and a reviewed verdict.

The dataset is published under CC BY 4.0 at:
https://chatbot.impactaiinc.com/benchmark/questions.json

To download it here and print its summary:

```
python3 scripts/fetch_published_audit.py
```

That saves it as `data/impact-ai-audit-2026-09-19.json`.

## Fields in each record

| Field | Meaning |
| --- | --- |
| `id` | Record name, such as `exact-0` or `typo-0`. |
| `block` | Cohort: how the question was asked. |
| `q` | The question as asked. |
| `ref` | The approved reference answer. |
| `response` | What the assistant replied. |
| `ms` | Response time in milliseconds. |
| `wasAIGenerated` | `false` when the reply came from the approved answers with no language-model call. |
| `confidenceLevel` | How sure the matcher was: `high`, `medium` or `no_match`. |
| `verdict` | Reviewed result: `correct`, `partial` or `wrong`. |
| `fabricated` | `true` if the reply stated something false. |
| `note` | The reviewer's note. |
