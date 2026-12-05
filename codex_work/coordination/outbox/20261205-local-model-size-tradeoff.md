# Local Exam Model Size Trade-off: 4B Baseline + 9B Challenger

- Date: 2026-12-05 (Asia/Shanghai)
- Request ID: GPU-EXAM-MODEL-SCALE-012
- Status: Model-selection decision recorded; no new model downloaded or run.

## User question

Should the exam assistant use a better / stronger local model rather than immediately settling on Qwen3.5-4B?

## Recommendation

Use a staged comparison rather than selecting solely by parameter count:

1. Qwen3.5-4B Q4_K_M remains the **deployment baseline**. It is around 2.7–2.8 GB and is more plausible on the user's RTX 3060 Laptop 6GB VRAM / ~14GB system RAM.
2. Qwen3.5-9B Q4_K_M becomes the **quality challenger**. Its official model-card general benchmarks are higher than 4B on several knowledge/STEM and reasoning benchmarks, but the GGUF weight file is about 5.8–6.2 GB. It cannot be assumed to fit entirely in 6GB VRAM once runtime, buffers and KV cache are included. It will require CPU/GPU hybrid loading and may pressure 14GB system RAM or run too slowly.
3. Qwen3-4B-Instruct-2507 Q4_K_M is demoted to a later lightweight fallback, not the primary challenger.
4. Do not use Qwen3.8-27B or Qwen4-35B-A3B locally on this laptop. Qwen4-35B-A3B's ~3.8B active parameters do not mean a 3.8B total model: the announced design has ~35B main parameters plus ~20.5B PLE parameters.

## Evidence

Qwen's official Qwen3.5-9B model card compares the 9B and 4B variants:
- MMLU-Pro: 82.5 vs 79.1
- C-Eval: 88.2 vs 85.1
- GPQA Diamond: 81.7 vs 76.2
- HMMT Feb 25: 83.2 vs 74.0
- LiveCodeBench v6: 65.6 vs 55.8

These are vendor-reported general benchmarks, not GPU-course exam scores. The actual 10-question test set remains the decision authority.

GGUF sizes vary slightly by conversion/distribution:
- Qwen3.5-4B Q4_K_M: approx. 2.7–2.8 GB.
- Qwen3.5-9B Q4_K_M: approx. 5.8–6.2 GB.

Sources:
- https://huggingface.co/Qwen/Qwen3.5-9B
- https://huggingface.co/Qwen/Qwen3.5-4B
- https://huggingface.co/SoAIHQ/Qwen3.5-9B-GGUF
- https://huggingface.co/bartowski/Qwen_Qwen3.5-9B-GGUF
- https://huggingface.co/blog/qwen4

## Evaluation plan

Once Bionic's network/runtime problem is resolved:

1. Install CUDA llama.cpp Runtime.
2. Download and load Qwen3.5-4B Q4_K_M at 4K context; complete smoke tests.
3. Only if baseline works and there is sufficient disk space, download Qwen3.5-9B Q4_K_M.
4. Test 9B at 4K context with partial CPU/GPU offload. Record peak RAM/VRAM, load time, first-token latency, tokens/s, OOM/pagefile behavior.
5. Run the exact same 10 GENERATED questions, same knowledge corpus, system prompt, retrieval results, context and decoding settings for both models.
6. Score correctness, derivation completeness, source/page accuracy, hallucinations, latency and memory.
7. Choose 9B only if it yields meaningful improvement without unacceptable memory/speed degradation. Otherwise keep 4B and improve retrieval/notes.

## Current deployment blocker

User's screenshots show Bionic Runtime has 0 installed engines, with CUDA llama.cpp Windows v2.86.0 (632.06 MB) available. Bionic Explore shows Network connection failed / Hugging Face search failed, while user confirms Chrome can open Hugging Face and LM Studio. No runtime or model has been downloaded yet. Resolve Bionic app proxy/network access before proceeding.

## Updated project files

- `course_exam_2026/MODEL_UPDATE_POLICY.md`
- `course_exam_2026/TASKBOOK.md`
- `course_exam_2026/PROGRESS.md`
- `coordination/CHATGPT_LATEST.md`

## Evidence boundary

This is a literature/model-card comparison and hardware-feasibility estimate. No model was downloaded or benchmarked on the user's laptop. Do not report 9B performance or RAM/VRAM use as measured facts.
