---
name: llm-cost-latency-optimizer
description: Audit and optimize LLM API costs, token budgets, prompt caching, model routing, batching, and streaming latency. Use when the user asks to reduce OpenAI/Gemini/Anthropic API spend, estimate monthly token costs, speed up slow AI responses, design small-to-large model routing, or optimize context window usage.
license: Commercial (see LICENSE)
---

# llm-cost-latency-optimizer

Lower AI inference bills and p95 latency systematically using quantitative token math before sacrificing output quality.

## When to Use

- Estimating monthly LLM API spend before launching a feature
- Investigating unexpectedly high token bills or slow Time-To-First-Token (TTFT)
- Designing tiered model routing (fast/cheap model for simple tasks, frontier model for complex tasks)
- Structuring prompts to maximize prefix/context caching and batch API discounts

## Steps

1. Measure the baseline token profile:
   - Break down average input tokens (system prompt + context + user query), output tokens, requests/day, and current p50/p95 latency.
   - Run `python3 scripts/estimate_llm_cost.py` (path relative to this skill's folder; from the unzipped package root the same command is `python3 skills/llm-cost-latency-optimizer/scripts/estimate_llm_cost.py`) with the provider's current per-million-token pricing to establish monthly baseline cost.

2. Apply zero-quality-loss optimizations first:
   - Prompt caching: place static system instructions, schemas, and few-shot examples at the top of the prompt so repeated prefixes hit cache.
   - Output bounding: trim verbose preambles, use concise JSON keys, and set sensible `max_tokens` limits.
   - Batch APIs: move offline jobs (enrichment, evals, nightly summaries) to async batch endpoints.
   - Streaming: enable SSE streaming on interactive UIs to cut perceived latency (TTFT).

3. Introduce tiered model routing:
   - Route classification, extraction, and simple formatting to a fast small model.
   - Escalate only ambiguous, multi-step, or low-confidence cases to a larger reasoning model.

4. Re-run evals after every optimization:
   - Verify quality pass rate stays within your target threshold while tracking dollar savings and p95 latency reduction.

## Reference

See `references/cost-optimization-playbook.md` for the ordered optimization ladder with typical savings, prompt caching rules, routing design with a kill switch, and a latency budget breakdown.

## Gotchas

- Output tokens typically cost 3x-5x more than input tokens and dominate total generation latency; shortening verbose outputs often yields the biggest win.
- Putting timestamps or user IDs at the very start of a system prompt breaks prefix caching on every request.
- Never hardcode stale provider pricing from memory; always pass current rates to the estimator script.
