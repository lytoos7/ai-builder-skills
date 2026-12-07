---
name: multimodal-ai-pipeline
description: Architect multimodal AI pipelines for images, scanned PDFs, audio, and video including preprocessing, OCR vs vision-LLM routing, token budgeting, and structured extraction. Use when the user asks to process images/PDFs/audio/video with LLMs, extract structured JSON from receipts or documents, transcribe and summarize media, or optimize multimodal token costs.
license: Commercial (see LICENSE)
---

# multimodal-ai-pipeline

Build accurate, cost-efficient multimodal pipelines by choosing the right preprocessing step and media resolution before calling vision or audio models.

## When to Use

- Extracting structured JSON from invoices, forms, screenshots, or complex multi-page PDFs
- Building audio transcription + speaker/timestamp analysis pipelines
- Analyzing video clips via keyframe sampling and audio transcript alignment
- Cutting high multimodal token bills or fixing OCR/vision extraction errors

## Steps

1. Route each media type to the cheapest accurate pipeline:
   - Native digital PDFs with selectable text: extract text/tables programmatically first (`pdfplumber`/`pypdf`); send page images to a vision model only for charts, diagrams, or scanned pages.
   - Scanned documents and complex layouts: render pages at 150-200 DPI PNG and send to a multimodal model with a strict JSON output schema.
   - Audio/Video: transcribe with word-level timestamps (e.g. Whisper/ASR) and sample video keyframes only when visual context changes or at fixed intervals.

2. Control media resolution and token budget:
   - Resize oversized images to the target model's optimal resolution (see `references/multimodal-preprocessing-guide.md`) while keeping small text legible.
   - Batch independent pages or frames in parallel with bounded concurrency and retry/backoff.

3. Enforce verification on extracted fields:
   - Require `null` for illegible or missing fields instead of guessing.
   - Cross-check numeric totals (e.g. invoice subtotal + tax == total) in deterministic Python code after extraction.

## Gotchas

- Sending raw 4K screenshots or uncompressed multi-megabyte images wastes tokens and latency without improving accuracy.
- Vision models can still misread tiny rotated text or low-contrast numbers; always verify math totals deterministically in code.
- For long videos, sending every frame explodes context; combine scene-change keyframe sampling with audio transcripts.
