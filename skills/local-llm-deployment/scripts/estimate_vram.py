#!/usr/bin/env python3
'''Estimate GPU VRAM requirements for serving an open-weight LLM.'''

import argparse
import math


def main() -> int:
    parser = argparse.ArgumentParser(description="Estimate LLM GPU VRAM usage (GB).")
    parser.add_argument("--params-b", type=float, required=True, help="Model size in billions of parameters (e.g. 8, 32, 70)")
    parser.add_argument("--bits", type=float, default=4.5, help="Effective bits per weight (e.g. 16=FP16, 8=FP8/Q8, 4.5=Q4_K_M)")
    parser.add_argument("--context-k", type=float, default=8.0, help="Max context length in thousands of tokens (e.g. 8 for 8k)")
    parser.add_argument("--concurrency", type=int, default=1, help="Number of concurrent active sequences")
    parser.add_argument("--kv-gb-per-1k-per-10b", type=float, default=0.05, help="Approx KV cache GB per 1k tokens per 10B params (GQA default ~0.05)")
    args = parser.parse_args()

    # NaN slips past every range check below (all comparisons are False),
    # and Infinity produces meaningless totals; reject both up front.
    for field in ("params_b", "bits", "context_k", "kv_gb_per_1k_per_10b"):
        if not math.isfinite(getattr(args, field)):
            parser.error(f"--{field.replace('_', '-')} must be a finite number")
    if args.params_b <= 0:
        parser.error("--params-b must be positive")
    if not 1 <= args.bits <= 32:
        parser.error("--bits must be between 1 and 32")
    if args.context_k <= 0:
        parser.error("--context-k must be positive")
    if args.concurrency < 1:
        parser.error("--concurrency must be at least 1")
    if args.kv_gb_per_1k_per_10b <= 0:
        parser.error("--kv-gb-per-1k-per-10b must be positive")

    # Weights in GB (decimal -> binary GiB approx)
    weights_gb = (args.params_b * 1e9 * (args.bits / 8.0)) / (1024 ** 3)
    kv_cache_gb = args.kv_gb_per_1k_per_10b * (args.params_b / 10.0) * args.context_k * args.concurrency
    overhead_gb = max(1.0, (weights_gb + kv_cache_gb) * 0.15)
    total_gb = weights_gb + kv_cache_gb + overhead_gb

    print(f"Model weights ({args.params_b}B @ {args.bits}-bit) : {weights_gb:.2f} GB")
    print(f"KV cache ({args.context_k}k x {args.concurrency} seq)     : {kv_cache_gb:.2f} GB")
    print(f"Runtime/activation overhead       : {overhead_gb:.2f} GB")
    print(f"Estimated total VRAM required     : {total_gb:.2f} GB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
