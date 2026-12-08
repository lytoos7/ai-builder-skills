---
name: fine-tuning-dataset-curator
description: Prepare, clean, deduplicate, and validate JSONL instruction and chat datasets for LLM fine-tuning (SFT, LoRA, QLoRA, DPO). Use when the user asks to create a fine-tuning dataset, validate JSONL training data, remove duplicates or low-quality examples, split train/validation sets, or check whether fine-tuning is needed over prompting/RAG.
license: Commercial (see LICENSE)
---

# fine-tuning-dataset-curator

Curate clean, leak-free fine-tuning datasets and verify that fine-tuning is actually the right lever before training.

## When to Use

- Deciding between prompting, RAG, and fine-tuning (SFT/LoRA/DPO)
- Converting raw logs or domain examples into chat-format JSONL (`messages`)
- Auditing a training dataset for schema errors, empty turns, duplicates, or PII
- Creating stratified train/validation splits with zero data leakage

## Steps

1. Confirm fine-tuning is justified:
   - Use RAG for changing facts or external knowledge.
   - Use fine-tuning when you need consistent tone, strict formatting, domain reasoning style, or distilling a large model into a smaller faster model.

2. Standardize the dataset schema:
   - Format each line as JSONL with a `messages` array containing `role` (`system`, `user`, `assistant`) and non-empty `content`.
   - Ensure the final message in every SFT training row has `role: "assistant"`.

3. Clean and validate deterministically:
   - Run `python3 scripts/validate_jsonl_dataset.py <dataset.jsonl>` (path relative to this skill's folder; from the unzipped package root the same command is `python3 skills/fine-tuning-dataset-curator/scripts/validate_jsonl_dataset.py <dataset.jsonl>`; this skill also ships a ready-to-try sample at `examples/sample-dataset.jsonl` inside this skill's folder) to detect malformed JSON, invalid roles, empty content, exact duplicates, and extreme length outliers.
   - Scrub PII (emails, phone numbers, API keys) and remove refusals or low-quality assistant outputs.

4. Split cleanly before training:
   - Hold out 5-10% (minimum 50-100 examples) for validation.
   - Group related conversations or document IDs into the same split so validation never leaks training examples.

## Reference

See `references/dataset-quality-guide.md` for the full cleaning pipeline (schema, secrets, exact and near dedup, quality, length), split hygiene, DPO pair construction, and red flags that should stop a training run.

## Gotchas

- 500 high-quality, manually verified examples routinely outperform 50,000 noisy scraped examples.
- Near-duplicate prompts across train and validation inflate validation accuracy and hide overfitting.
- Always check token length distribution against your model's max sequence length so assistant answers are not silently truncated during training.
