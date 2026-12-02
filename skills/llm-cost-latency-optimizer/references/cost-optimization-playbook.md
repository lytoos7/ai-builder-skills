# Cost Optimization Playbook

Apply the ladder top-down. Each rung is cheaper to implement than the next
and risks less quality. Estimate savings with
`scripts/estimate_llm_cost.py` before and after each rung, and re-run evals
after every change.

## The Optimization Ladder

| Order | Lever | Typical saving | Quality risk |
| :--- | :--- | :--- | :--- |
| 1 | Prompt caching on static prefixes | 50-90% of cached input cost | None |
| 2 | Output bounding (max_tokens, concise formats) | 20-50% of output cost | Low |
| 3 | Batch API for offline work | ~50% on batched calls | None (latency-tolerant jobs) |
| 4 | Context trimming (retrieval, history windows) | 20-60% of input cost | Medium |
| 5 | Model routing to smaller tiers | 50-90% on routed traffic | Medium |
| 6 | Self-hosting open weights | Varies; wins only at sustained volume | High (ops burden) |

## Prompt Caching Rules

- Put everything static first: system instructions, schemas, few-shot
  examples, tool definitions. Put everything variable last: user input,
  timestamps, retrieved documents.
- One changing character in the prefix invalidates the cache for everything
  after it. Audit for hidden variables (dates, user names, session IDs)
  inside supposedly static blocks.
- Measure the actual cache hit rate from provider usage reports; a
  well-structured prompt should exceed 70% cached input tokens on
  repetitive workloads. Below that, the prefix is not as static as you
  think.

## Routing Design

- Route on task type first (classification, extraction, drafting,
  reasoning), not on user tier; task type predicts difficulty better.
- Send the small model's low-confidence outputs to the large model instead
  of routing everything uncertain by hand. A cheap confidence signal:
  self-consistency over 2-3 samples, or a schema-validation failure.
- Log every routing decision with the task type and outcome. Without logs,
  a quality complaint cannot be traced to a routing rule.
- Keep a kill switch: one config flag that routes everything to the
  frontier model while you investigate a quality incident.

## Latency Budget

Total response time splits into queueing, TTFT (network + prefill), and
generation (output tokens / decode speed). Attack the term that dominates:

- **Long inputs, short outputs** (summarize, classify): prefill-bound.
  Trim context and cache prefixes.
- **Short inputs, long outputs** (drafting, code): decode-bound. Fewer
  output tokens or a faster model; streaming improves perceived latency
  but not total time.
- **Spiky traffic**: queue-bound. Batch, queue with honest wait states, or
  provision for p95 rather than mean load.

## Measurement Checklist

- [ ] Baseline recorded: requests/day, avg input/output tokens, cache hit
      rate, p50/p95 latency, monthly cost from the estimator
- [ ] One lever applied at a time, eval pass rate re-measured after each
- [ ] Savings verified in the provider bill after one full billing cycle,
      not just in the estimator
- [ ] Pricing inputs refreshed: provider prices change, and an old rate in
      the estimator silently falsifies every projection
