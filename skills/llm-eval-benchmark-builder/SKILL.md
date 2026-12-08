---
name: llm-eval-benchmark-builder
description: Build automated LLM evaluation harnesses, golden datasets, deterministic assertions, and LLM-as-a-judge scoring scripts. Use when the user asks to evaluate an AI app, compare two LLM models or prompts, build a benchmark dataset, set up LLM-as-a-judge grading, or prevent regressions in CI.
license: Commercial (see LICENSE)
---

# llm-eval-benchmark-builder

Replace "vibe checks" with repeatable evaluation suites that combine fast deterministic checks and calibrated rubric scoring.

## When to Use

- Comparing two models, prompts, or RAG configurations quantitatively
- Setting up an evaluation dataset from production logs or failure modes
- Designing LLM-as-a-judge rubrics without position or verbosity bias
- Running automated pass-rate and latency regressions before release

## Steps

1. Curate a representative golden dataset (`JSONL`):
   - Include at least 30-50 cases covering common user queries, edge cases, and past production bugs.
   - Store `id`, `input`, `expected` (or reference facts), and `tags` (category, difficulty) per line.

2. Layer evaluators from cheapest to most flexible:
   - Tier 1 (Deterministic): JSON schema validation, regex/keyword checks, exact match, citation existence, latency ceiling.
   - Tier 2 (Semantic / LLM-as-a-Judge): Binary pass/fail per criterion (faithfulness, helpfulness, tone) with required short reasoning before the verdict.

3. Run scoring and compare baselines:
   - Execute `python3 scripts/score_evals.py <results.jsonl>` (path relative to this skill's folder; from the unzipped package root the same command is `python3 skills/llm-eval-benchmark-builder/scripts/score_evals.py <results.jsonl>`; this skill also ships ready-to-try samples at `examples/sample-results.jsonl` and `examples/sample-baseline.jsonl` inside this skill's folder) to compute pass rates, category breakdowns, and latency percentiles (p50/p95).
   - Compare candidate vs. baseline on the exact same dataset before deciding to ship.

4. Calibrate LLM judges against human labels:
   - Manually grade 20-30 samples and verify judge agreement (>= 85% agreement) before trusting automated judge scores.

## Reference

See `references/eval-design-guide.md` for case sourcing, set sizing and stratification, metric selection per task type, contamination control, and CI gating thresholds.

## Gotchas

- Prefer binary (pass/fail) criteria over 1-10 Likert scales for LLM judges; binary rubrics are far more consistent across runs.
- In pairwise model comparisons, randomize A/B order to avoid position bias.
- Keep a small held-out test set that you never inspect while tuning prompts so you detect overfitting.
