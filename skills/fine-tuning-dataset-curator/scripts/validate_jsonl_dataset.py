#!/usr/bin/env python3
'''Validate a chat-format JSONL dataset for SFT fine-tuning.'''

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

VALID_ROLES = {"system", "user", "assistant", "tool"}
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
SECRET_RE = re.compile(r"\b(?:sk-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{35}|ghp_[A-Za-z0-9]{36})\b")
# The character class above includes "-" and "_" so modern hyphenated keys are
# caught: OpenAI project keys (sk-proj-...), Anthropic keys (sk-ant-api03-...),
# and legacy sk-... keys all match the sk- branch.


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate chat-format JSONL datasets for SFT/LoRA fine-tuning."
    )
    parser.add_argument("dataset_file", type=Path, help="Path to JSONL dataset file")
    parser.add_argument(
        "--max-chars",
        type=int,
        default=32000,
        help="Warn when a single row exceeds this total character length (default: 32000)",
    )
    args = parser.parse_args()

    if args.max_chars <= 0:
        parser.error("--max-chars must be a positive integer")

    if args.dataset_file.is_dir():
        print(f"Error: Expected a file but found a directory: {args.dataset_file}", file=sys.stderr)
        return 1

    if not args.dataset_file.exists():
        print(f"Error: File not found: {args.dataset_file}", file=sys.stderr)
        return 1

    try:
        lines = args.dataset_file.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        print(f"Error: Could not read {args.dataset_file}: {exc}", file=sys.stderr)
        return 1

    if not lines:
        print(
            f"Error: Dataset file is empty (0 rows): {args.dataset_file}",
            file=sys.stderr,
        )
        return 1
    errors = []
    warnings = []
    seen_hashes = set()
    duplicates = 0
    char_lengths = []

    for idx, line in enumerate(lines, start=1):
        if not line.strip():
            errors.append(f"Line {idx}: empty line")
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"Line {idx}: invalid JSON ({exc})")
            continue

        if not isinstance(obj, dict):
            errors.append(
                f"Line {idx}: each row must be a JSON object with a 'messages' list, "
                f"got {type(obj).__name__}"
            )
            continue

        messages = obj.get("messages")
        if not isinstance(messages, list) or len(messages) < 2:
            errors.append(f"Line {idx}: 'messages' must be a list with at least 2 turns")
            continue

        total_chars = 0
        for m_idx, msg in enumerate(messages):
            if not isinstance(msg, dict):
                errors.append(
                    f"Line {idx} msg {m_idx}: each message must be a JSON object "
                    f"with 'role' and 'content', got {type(msg).__name__}"
                )
                continue
            role = msg.get("role")
            content = msg.get("content")
            if role not in VALID_ROLES:
                errors.append(f"Line {idx} msg {m_idx}: invalid role '{role}'")
            if not isinstance(content, str) or not content.strip():
                errors.append(f"Line {idx} msg {m_idx}: empty or non-string content")
            else:
                total_chars += len(content)
                if SECRET_RE.search(content):
                    warnings.append(f"Line {idx} msg {m_idx}: possible API key/secret detected")
                if EMAIL_RE.search(content):
                    warnings.append(f"Line {idx} msg {m_idx}: email address detected (review for PII)")

        last_msg = messages[-1]
        if not isinstance(last_msg, dict) or last_msg.get("role") != "assistant":
            errors.append(f"Line {idx}: final turn must have role 'assistant'")

        if total_chars > args.max_chars:
            warnings.append(f"Line {idx}: length {total_chars} chars exceeds --max-chars ({args.max_chars})")

        digest = hashlib.sha256(json.dumps(messages, sort_keys=True).encode("utf-8")).hexdigest()
        if digest in seen_hashes:
            duplicates += 1
        seen_hashes.add(digest)
        char_lengths.append(total_chars)

    print(f"Rows scanned : {len(lines)}")
    print(f"Unique rows  : {len(seen_hashes)}")
    print(f"Duplicates   : {duplicates}")
    if char_lengths:
        print(f"Avg chars/row: {sum(char_lengths) / len(char_lengths):.1f}")
        print(f"Max chars/row: {max(char_lengths)}")

    if warnings:
        print(f"\nWarnings ({len(warnings)}):")
        for w in warnings[:15]:
            print(f"  - {w}")

    if errors:
        print(f"\nFound {len(errors)} error(s):", file=sys.stderr)
        for e in errors[:25]:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("\nDataset schema check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
