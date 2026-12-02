# Evaluation Design Guide

How to build a benchmark that measures what production will actually punish,
instead of a demo set that every model passes.

## Sourcing Cases

- **Production logs first.** Sample real user inputs, weighted toward the
  queries users actually send, not the queries you wish they sent. Anonymize
  before storing.
- **Failure modes second.** Every production incident, bad-output report, and
  support complaint becomes a permanent regression case. These are the
  highest-value rows in the set.
- **Adversarial cases third.** Empty inputs, contradictory instructions,
  other languages, oversized pasted content, and instructions embedded in
  user data.
- **Synthetic cases last.** Use them to fill coverage gaps (rare categories),
  never as the majority; synthetic data reflects the generator's blind spots.

## Sizing and Stratification

| Set size | What it can support |
| :--- | :--- |
| 30-50 cases | Smoke tests and prompt sanity checks only |
| 100-300 cases | Release gating for a single feature, if stratified |
| 500+ cases | Model selection decisions and published quality claims |

- Stratify by category, difficulty, and input length so a pass-rate change
  can be localized ("extraction regressed, chat did not").
- A 2-point pass-rate difference on 100 cases is noise. Report the case
  count next to every percentage, and compare candidates on identical sets.
- Keep the held-out set frozen. The moment you tune against it, it becomes
  training data and stops detecting overfitting.

## Choosing Metrics per Task Type

| Task | Primary metric | Avoid |
| :--- | :--- | :--- |
| Classification / extraction | Exact match or field-level F1 | LLM judge (slower, noisier) |
| Structured generation | Schema validity rate, then field accuracy | Judging raw text quality |
| Open-ended chat | Binary rubric pass rate per criterion | Single 1-10 overall score |
| RAG answers | Faithfulness + citation precision/recall | BLEU/ROUGE against a reference |
| Code generation | Test-suite pass rate | Human-style review at scale |

## Contamination and Leakage

- Never let benchmark inputs appear in fine-tuning data or few-shot prompts.
- Rotate or retire cases that have been public for a long time; popular
  public benchmarks leak into training corpora.
- Store the dataset version with every result file. A score without a
  dataset version is not reproducible.

## Gating in CI

- **Block release** on: schema validity below 100% for structured outputs,
  any regression case tied to a past incident failing, or pass rate dropping
  more than an agreed threshold (commonly 2-3 points) versus baseline.
- **Warn only** on: latency p95 increases under 20%, judge-score drift on
  open-ended criteria.
- Run the cheap deterministic tier on every commit; run the judge tier on
  release branches or nightly, where its cost and runtime are acceptable.

## Reading a Regression Report

1. Diff per category first; aggregate pass rate hides localized breakage.
2. Read five actual failing outputs before touching the prompt. Aggregate
   scores tell you where, examples tell you why.
3. Classify each failure: retrieval, reasoning, formatting, or instruction
   following. Each class has a different fix, and prompt edits aimed at the
   wrong class create new failures elsewhere.
