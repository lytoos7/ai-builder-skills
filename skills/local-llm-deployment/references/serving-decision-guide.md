# Serving Decision Guide

Decisions to make, in order, before downloading a single weight file.

## Engine Selection

| Situation | Engine | Why |
| :--- | :--- | :--- |
| One developer, laptop or workstation | Ollama | Zero-config, GGUF library, good enough at concurrency 1-4 |
| Embedded or CPU-only edge box | llama.cpp | Finest control over threads, quantization, and memory mapping |
| Production API, many concurrent users | vLLM | Continuous batching and PagedAttention multiply throughput per GPU |
| Multi-GPU single model, research serving | vLLM (tensor parallel) | Mature sharding without custom code |

Rule of thumb: if two or more users will wait on the same GPU at once,
skip Ollama and start with vLLM.

## Quantization Selection

| Format | Bits | Quality impact | Use when |
| :--- | :--- | :--- | :--- |
| FP16 / BF16 | 16 | Reference quality | VRAM is plentiful, accuracy is critical |
| FP8 | 8 | Near-lossless on supported GPUs | Hopper/Ada servers on vLLM |
| Q8_0 (GGUF) | 8 | Near-lossless | Single-user with VRAM headroom |
| AWQ / GPTQ | 4 | Small, task-dependent loss | Server GPUs where FP8 is unavailable |
| Q4_K_M (GGUF) | ~4.8 | Noticeable on hard reasoning, fine for chat | Default single-user choice |
| Q3 and below | 3 | Clear degradation | Only when nothing else fits; prefer a smaller model at Q4 |

Never quantize below 4 bits to force a big model onto a small GPU; a
smaller model at Q4_K_M almost always beats a bigger model at Q2/Q3.

## VRAM Budget Beyond the Weights

Estimate with `scripts/estimate_vram.py`, then sanity-check the three
non-weight consumers:

- **KV cache** grows with context length x concurrent sequences. A 128k
  context at high concurrency can exceed the weights; cap
  `--max-model-len` to the longest context your app truly sends.
- **Activations and runtime**: budget roughly 1 GB plus 5-10% of weights.
- **Headroom**: keep 15-20% of total VRAM free. Fragmentation and spikes
  turn a "just fits" deployment into random OOM crashes under load.

## Throughput Tuning Knobs (vLLM)

- `--gpu-memory-utilization 0.90`: gives the KV cache room to batch.
- `--max-num-seqs`: raise until p95 latency, not throughput, says stop.
- Continuous batching rewards steady traffic; bursty traffic needs an
  autoscaling queue in front, not a bigger static batch.
- Measure TTFT and tokens/sec separately. Users feel TTFT; capacity
  planning needs tokens/sec; optimizing one can hurt the other.

## Pre-Launch Benchmark Checklist

- [ ] TTFT and p95 latency measured at expected peak concurrency, not at 1
- [ ] Longest realistic prompt tested (KV cache worst case)
- [ ] Restart behavior tested: model reload time counted in downtime budget
- [ ] Fallback defined for OOM: shorter context cap or a smaller model,
      never a silent crash loop
