#!/usr/bin/env python3
"""Estimate monthly LLM API cost with optional prompt cache hit rate."""

import argparse
import math


def main() -> int:
    parser = argparse.ArgumentParser(description="Estimate monthly LLM inference cost.")
    parser.add_argument("--requests-per-day", type=float, required=True, help="Daily request volume")
    parser.add_argument("--avg-input-tokens", type=float, required=True, help="Average input tokens per request")
    parser.add_argument("--avg-output-tokens", type=float, required=True, help="Average output tokens per request")
    parser.add_argument("--input-price-per-1m", type=float, required=True, help="USD per 1M uncached input tokens")
    parser.add_argument("--output-price-per-1m", type=float, required=True, help="USD per 1M output tokens")
    parser.add_argument("--cache-hit-rate", type=float, default=0.0, help="Fraction of input tokens cached (0.0-1.0)")
    # NOTE: argparse expands help text with %-formatting, so a literal percent
    # sign must be written as %%. "75% off" crashed --help with a TypeError.
    parser.add_argument("--cached-input-discount", type=float, default=0.75, help="Discount on cached input tokens (e.g. 0.75 = 75%% off)")
    parser.add_argument("--days", type=int, default=30, help="Billing days (default: 30)")
    args = parser.parse_args()

    # NaN slips past the negativity checks below (all comparisons are
    # False), and Infinity produces meaningless totals; reject both first.
    for field in ("requests_per_day", "avg_input_tokens", "avg_output_tokens",
                  "input_price_per_1m", "output_price_per_1m",
                  "cache_hit_rate", "cached_input_discount"):
        if not math.isfinite(getattr(args, field)):
            parser.error(f"--{field.replace('_', '-')} must be a finite number")
    if not 0.0 <= args.cache_hit_rate <= 1.0:
        parser.error("--cache-hit-rate must be between 0.0 and 1.0")
    if not 0.0 <= args.cached_input_discount <= 1.0:
        parser.error("--cached-input-discount must be between 0.0 and 1.0")
    for field in ("requests_per_day", "avg_input_tokens", "avg_output_tokens",
                  "input_price_per_1m", "output_price_per_1m"):
        if getattr(args, field) < 0:
            parser.error(f"--{field.replace('_', '-')} must not be negative")
    if args.days <= 0:
        parser.error("--days must be a positive integer")

    monthly_reqs = args.requests_per_day * args.days
    total_input_m = (monthly_reqs * args.avg_input_tokens) / 1_000_000.0
    total_output_m = (monthly_reqs * args.avg_output_tokens) / 1_000_000.0

    cached_m = total_input_m * args.cache_hit_rate
    uncached_m = total_input_m - cached_m
    cached_price = args.input_price_per_1m * (1.0 - args.cached_input_discount)

    input_cost = (uncached_m * args.input_price_per_1m) + (cached_m * cached_price)
    output_cost = total_output_m * args.output_price_per_1m
    total_cost = input_cost + output_cost

    print(f"Monthly requests     : {monthly_reqs:,.0f}")
    print(f"Monthly input tokens : {total_input_m:,.2f}M (cached: {cached_m:,.2f}M)")
    print(f"Monthly output tokens: {total_output_m:,.2f}M")
    print(f"Input cost           : ${input_cost:,.2f}")
    print(f"Output cost          : ${output_cost:,.2f}")
    print(f"Total monthly cost   : ${total_cost:,.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
