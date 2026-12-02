# Multimodal Preprocessing Guide

Preprocessing decides both accuracy and cost in a multimodal pipeline: the
model can only read what survives resizing, and every pixel or audio second
you send is billed. Prepare each modality with the targets below, then verify
with the post-extraction checks.

## Images & Scanned PDFs

- **Text-heavy documents (invoices, forms, contracts)**: Render at 150-200 DPI;
  keep width around 1200-1600 px so small fonts stay readable.
- **UI screenshots / general photos**: Cap longest edge at 1024-1280 px to save
  vision tokens.
- **Format**: JPEG (quality 85) for photos; PNG for crisp text, charts, and
  diagrams. Never upscale a small image: upscaling adds tokens, not detail.
- **Multi-page PDFs**: Render and send only the pages that can contain the
  answer (cover, totals, signatures) when the task allows it; page count is
  the dominant cost driver in document pipelines.
- **Orientation**: Apply EXIF rotation before sending. Many vision models
  silently misread sideways text instead of reporting it.

## Image Token Budgeting

Providers bill images by size, with different formulas (fixed price per image,
per tile, or per megapixel). Budget with the provider's current formula, and
use these rules of thumb to keep the bill predictable:

| Content type | Longest edge | Why |
| :--- | :--- | :--- |
| Handwriting, receipts, dense forms | 1600-2048 px | Stroke-level detail is the information |
| Printed documents, slides | 1200-1600 px | Body text stays legible |
| Screenshots, diagrams | 1024-1280 px | UI text is large and high-contrast |
| Photos for captioning / classification | 768-1024 px | Semantics survive aggressive downscaling |

If a detail is small relative to the frame (a serial number, one cell in a
table), crop to the region of interest and send the crop plus a downscaled
full frame for context. Two small images are cheaper and more accurate than
one huge one.

## Audio

- **Format**: Downsample to 16 kHz mono WAV/MP3 before ASR to cut upload size
  without hurting transcription quality.
- **Chunking**: Split recordings longer than ~10 minutes at silence
  boundaries, keep 1-2 s of overlap, and stitch transcripts with timestamps so
  no word is lost or duplicated at a seam.
- **Noise**: Loudness-normalize to about -16 LUFS for speech. Do not apply
  aggressive noise reduction before ASR; it clips consonants and proper nouns.
- **Speaker labels**: If diarization matters (meetings, interviews), diarize
  first and transcribe per speaker segment; asking ASR for both in one pass
  degrades both outputs.

## Video

- Extract the audio track for speech; most "video understanding" tasks are
  90% transcript.
- Sample 0.5-1 fps for slow content (lectures, surveillance review) or use
  scene-change keyframes for fast content. Uniform 1 fps sampling of a
  10-minute video is 600 frames; scene-change sampling usually captures the
  same events in 30-80 frames.
- Deduplicate near-identical frames (perceptual hash or pixel-diff threshold)
  before sending; static scenes otherwise dominate the token bill.

## Post-Extraction Checks

- Validate output against a JSON Schema; reject and retry on mismatch instead
  of passing malformed data downstream.
- Run arithmetic checksums on extracted tables and totals (line items must
  sum to the stated total) and flag mismatches for human review.
- Spot-check low-confidence spans: if the ASR/OCR layer exposes confidence or
  the model hedges ("appears to be"), route those fields to a second pass at
  higher resolution or to a human.
- Keep the original file reference with every extracted record so any value
  can be traced back to its source page, frame, or timestamp.
