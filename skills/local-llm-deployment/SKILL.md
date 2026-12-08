---
name: local-llm-deployment
description: Plan and configure local or self-hosted open-weight LLM deployments including quantization selection (GGUF, AWQ, FP8), GPU VRAM estimation, and serving with Ollama or vLLM. Use when the user asks to run open-source LLMs locally, calculate GPU VRAM requirements, choose between Ollama and vLLM, or optimize self-hosted inference throughput.
license: Commercial (see LICENSE)
---

# local-llm-deployment

Size hardware accurately and pick the right serving engine before downloading weights or provisioning GPUs.

## When to Use

- Estimating whether an open-weight model (e.g. Llama, Qwen, Gemma, Mistral, DeepSeek) fits in available GPU VRAM
- Choosing between Ollama (local dev/single user) and vLLM (production multi-user throughput)
- Selecting quantization precision (FP16, FP8, INT8, INT4/Q4_K_M/AWQ)
- Tuning context length (`max_model_len`), KV cache memory, and batch concurrency

## Steps

1. Calculate VRAM before provisioning:
   - Run `python3 scripts/estimate_vram.py` (path relative to this skill's folder; from the unzipped package root the same command is `python3 skills/local-llm-deployment/scripts/estimate_vram.py`) with parameter count (billions), quantization bits, context length, and concurrent users.
   - Keep at least 15-20% VRAM headroom for CUDA runtime, activations, and KV cache spikes.

2. Pick the right serving engine:
   - Default to **Ollama** (or `llama.cpp`) for single-user laptops, workstations, and fast local prototyping.
   - Default to **vLLM** for production APIs needing high concurrency, continuous batching, PagedAttention, and OpenAI-compatible endpoints.

3. Choose a practical quantization baseline:
   - Single-user/edge (GGUF): start with `Q4_K_M` (best quality-to-VRAM ratio); step up to `Q6_K` or `Q8_0` if VRAM allows.
   - GPU server (vLLM): start with `FP8` (on Hopper/Ada GPUs) or `AWQ`/`GPTQ` 4-bit when VRAM-constrained.

4. Benchmark real workload latency and throughput:
   - Measure Time-To-First-Token (TTFT), tokens/sec per stream, and p95 latency under realistic concurrent load before finalizing GPU instance size.

## Reference

See `references/serving-decision-guide.md` for the engine selection table, quantization quality trade-offs, the non-weight VRAM budget, vLLM throughput knobs, and a pre-launch benchmark checklist.

## Gotchas

- Model weight size is only part of VRAM; long context windows (32k-128k) with high concurrency can make KV cache larger than the model weights themselves.
- Offloading layers partially to CPU RAM makes generation dramatically slower; prefer a smaller model that fits 100% in VRAM over a huge model spilling to CPU.
- Always cap `--max-model-len` to what your application actually needs so KV cache stays predictable.
