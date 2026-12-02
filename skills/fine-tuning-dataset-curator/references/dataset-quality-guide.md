# Dataset Quality Guide

Fine-tuning amplifies whatever is in the data, including its mistakes. This
guide is the cleaning pipeline to run before any training job, in order.

## The Cleaning Pipeline

1. **Schema pass.** Every row parses as JSON, has a `messages` array with
   valid roles, non-empty content, and ends with an assistant turn for SFT.
   The bundled validator (`scripts/validate_jsonl_dataset.py`) covers this.
2. **Secret and PII pass.** Scan for API keys, tokens, emails, phone
   numbers, and national IDs. A model trained on a secret can recite it.
   The validator warns on common key and email patterns; treat every
   warning as a manual review item, not noise.
3. **Exact dedup.** Identical rows add gradient weight, not knowledge.
   Keep one copy.
4. **Near-dedup.** Rows that differ only in whitespace, punctuation, or one
   name are duplicates for training purposes. Hash normalized text
   (lowercase, collapse whitespace, strip punctuation) and dedup on the
   hash; for large sets, MinHash over word shingles catches paraphrases.
5. **Quality pass.** Remove refusals ("As an AI..."), truncated answers,
   answers in the wrong language, and assistant turns that contradict the
   system instruction they were supposed to follow.
6. **Length pass.** Plot the token-length distribution. Rows above the
   training sequence length get truncated mid-answer and teach the model
   to stop abruptly; either raise the limit, split the row, or drop it.

## Split Hygiene

- Split by group, never by row, when rows share a source: same conversation,
  same document, same user, or same template must land in one split only.
- Validation that shares templates with training measures memorization, not
  generalization. Expect inflated scores and a production surprise.
- Keep the split ratio and the grouping key in a `dataset_card.md` next to
  the data so the split is reproducible.

## DPO / Preference Pairs

- Each pair needs a genuinely better `chosen` and a plausible `rejected`
  from the same prompt. Pairs where the rejected answer is gibberish teach
  nothing; the model already avoids gibberish.
- The most valuable rejected samples are the base model's own near-miss
  outputs: fluent, on-topic, and wrong in the specific way you want to fix.
- Watch length bias: if `chosen` is systematically longer, the model learns
  verbosity, not quality. Balance or trim.

## Red Flags That Should Stop a Training Run

| Signal | Likely cause | Action |
| :--- | :--- | :--- |
| >5% duplicate rows | Scraping without dedup | Re-run pipeline steps 3-4 |
| Validation accuracy near 100% | Leakage between splits | Re-split by group |
| One category >40% of rows | Sampling bias | Downsample or collect more of the rest |
| Assistant turns shorter than user turns | Log exports cut answers | Fix the export, not the model |
| Secrets or PII warnings | Raw production logs | Scrub and re-issue the dataset |

## How Much Data Is Enough

- **Style/format SFT:** 200-1,000 excellent examples usually suffice.
- **Domain behavior:** 1,000-10,000 curated examples, quality permitting.
- **More data helps only when it is as clean as the first batch.** Doubling
  a noisy dataset doubles the noise the model learns.
