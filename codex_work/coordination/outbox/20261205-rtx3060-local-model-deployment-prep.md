# RTX 3060 Laptop — Local Exam Model Deployment Preparation

- Date: 2026-12-05 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Request ID: GPU-EXAM-RTX3060-LOCAL-009
- Status: Documentation prepared; no local installation, model download, or inference has been performed.

## Hardware record

The prior user-provided/confirmed laptop record indicates:
- AMD Ryzen 7 5800H.
- NVIDIA GeForce RTX 3060 Laptop GPU, 6 GB GDDR6.
- Approximately 14 GB system RAM.

This is a historical configuration record, not a fresh device probe. The current driver version, available VRAM, and actual GPU visibility must be checked on the laptop with:

```powershell
nvidia-smi
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
```

## Deployment decisions

- Keep LM Studio as the first GUI-based runtime because the first objective is model loading and local document chat, not writing an application.
- Keep Qwen3.5-4B Q4_K_M as the first candidate; Qwen3-4B-Instruct-2507 Q4_K_M remains a fallback/comparison candidate.
- Start with 4K context for first load and basic smoke tests; increase to 8K only after confirming memory headroom.
- Use the LM Studio-managed CUDA-compatible llama.cpp Runtime on Windows NVIDIA if available. Do not install a separate CUDA Toolkit for the first test.
- Begin with Auto GPU Offload. If out-of-memory occurs, lower context first, then reduce GPU-offloaded layers and leave some layers on CPU.
- Do not infer total VRAM use from the GGUF file size. Weights, CUDA context, compute buffers and KV cache all consume memory.

## New system prompt

Created `codex_work/course_exam_2026/LOCAL_EXAM_ASSISTANT_PROMPT_v0.1.md`.

It defines:
- LOOKUP mode for finding source files/pages and summarizing evidence.
- SOLVE mode for condition parsing, source lookup, derivation and answer.
- Teacher-source priority and explicit distinction between classroom material, external supplements, inference and model background knowledge.
- No invented filenames, pages or teacher claims.
- Uncertainty and missing-evidence behavior.
- Course-specific cautions for SIMT, coalescing, shared banks, CUDA tiling, Triton, TileLang, cuTile, CANN and FlashAttention.
- No network/cloud dependency and no answer-key ingestion.

The prompt has not yet been tested against a running local model.

## Updated files

- `codex_work/course_exam_2026/LOCAL_MODEL_QUICKSTART.md`: added hardware check, CUDA Runtime selection, 4K→8K progression and VRAM monitoring.
- `codex_work/course_exam_2026/TASKBOOK.md`: recorded prior RTX 3060 6 GB hardware and conservative first-load plan.
- `codex_work/course_exam_2026/MODEL_UPDATE_POLICY.md`: updated memory and offload assumptions.
- `codex_work/course_exam_2026/PROGRESS.md`: tracked hardware-specific deployment prep and system prompt.
- `codex_work/course_exam_2026/README.md`: indexed system prompt.
- `codex_work/course_exam_2026/LOCAL_EXAM_ASSISTANT_PROMPT_v0.1.md`: new prompt.
- `codex_work/coordination/CHATGPT_LATEST.md`: updated next action and artifact pointers.

## User's next action

Run the two `nvidia-smi` commands in Windows PowerShell and provide the output. Then install LM Studio, download Qwen3.5-4B Q4_K_M and the compatible Runtime, and run the first load at 4K context. Report model load success, VRAM/RAM usage and generation speed.

## Evidence boundary

This handoff records only review of current GPU exam project documents and GitHub documentation writes. No access to the Windows filesystem or laptop GPU occurred. No model/runtime was downloaded or run. No H20 access or CUDA project changes occurred.
