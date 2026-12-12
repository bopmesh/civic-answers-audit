# Approved-answer file format

A verified-first assistant answers from a list of answers that real staff wrote and approved. This file format is a simple way to keep that list. It is plain JSON, so any office can edit it, review it and keep it under version control.

## Fields

| Field | Required | What it holds |
| --- | --- | --- |
| `id` | yes | A short, unique name for the answer, such as `trash-day`. |
| `question` | yes | The main way people ask it. |
| `variants` | no | Other ways people ask the same thing. These help any matcher, and make good test questions. |
| `answer` | yes | The approved answer, in plain language, exactly as residents should read it. |
| `source` | yes | Where the answer comes from: a policy, a schedule, a page of the town code. |
| `approved_by` | yes | The office or role that approved it. |
| `approved_on` | yes | The date it was approved (YYYY-MM-DD). |
| `review_by` | no | The date it should be checked again. |

The file also holds `organization`, `updated` and one `fallback` message: what the assistant says when no approved answer fits. A good fallback says plainly that it doesn't know and tells the person where a human can help.

## Why each answer carries its source and approver

Every reply can be traced to one row that a named office approved. When a fact changes, staff fix one row. Nothing needs retraining.

## Example

See [`examples/exampleton/answers.json`](../examples/exampleton/answers.json), a made-up town.

## Test questions

A test set is a JSON list of `{id, block, q, ref}`:

- `block` is the cohort: `exact` (the approved wording), `reworded`, `typo`, or `refusal` (questions the assistant should not answer).
- `ref` is the approved answer, or a key sentence from it. Leave it empty for `refusal` questions.

See [`examples/exampleton/questions.json`](../examples/exampleton/questions.json).
