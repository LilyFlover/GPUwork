# Cross-vendor Local Model Selection for GPU Exam Assistant

- Date: 2026-12-05 (Asia/Shanghai)
- Request ID: GPU-EXAM-MODEL-FAMILY-013
- Sender: ChatGPT / Huazai
- Status: Literature shortlist and project docs updated; no model downloaded or benchmarked on the user's laptop.

## User's clarification

The user asked why the project should use Qwen at all. The project must not treat Qwen as a mandatory family or predetermined winner.

## Recommendation

Select by course-specific results under the user's actual hardware, not vendor familiarity, parameter count or generic leaderboard position.

### Shortlist

1. **Qwen3.5-4B Q4_K_M** — candidate baseline; ~2.7–2.8 GB GGUF. Good Chinese/multilingual and coding-oriented all-round candidate, with relatively low estimated memory use.
2. **Microsoft Phi-4-mini-instruct Q4_K_M** — alternative small model; 3.8B, ~2.5 GB quantized estimate, MIT license. Microsoft describes it as suitable for memory/compute-constrained environments and strong math/logic reasoning; model card lists 24 languages including Chinese. Caveat: model card's publicly available training-data cutoff is June 2024; test Chinese technical explanations and CUDA performance.
3. **Google Gemma 4 E4B-it Q4_K_M** — non-Qwen quality challenger. GGUF is 8B total parameters, despite E4B naming; Q4_K_M file about 5.2–5.4 GB depending converter. More memory-intensive; expect hybrid CPU/GPU offload, monitor RAM and paging.

### Benchmark context

- Independent OpenWeights Bench uses a fixed 270-item battery across 13 categories. In the retrieved snapshot, Gemma 4 E4B-it scored 95.5 overall and 89.9 coding; Qwen3.5-4B scored 90.9 overall and 82.1 coding. Rank intervals are broad and overlap; do not treat the difference as statistically decisive or predictive of the GPU course exam.
- The same benchmark estimates ~7.9 GB memory for Gemma 4 E4B-it and ~3.2 GB for Qwen3.5-4B. These are not measurements on the user's RTX 3060 laptop. Its speed measurements were on a different backend/hardware and are not transferable.
- Phi-4-mini's model card describes 3.8B parameters, 128K context, memory-constrained use, math/logic reasoning, 24 supported languages including Chinese, and a June 2024 public training data cutoff.

Sources:
- https://huggingface.co/Qwen/Qwen3.5-4B
- https://huggingface.co/microsoft/Phi-4-mini-instruct
- https://huggingface.co/google/gemma-4-E4B-it
- https://huggingface.co/ggml-org/gemma-4-E4B-it-GGUF
- https://openweightsbench.com/best/category/coding
- https://openweightsbench.com/models/qwen-qwen3-5-4b

## Evaluation design

- First resolve Bionic's network/runtime setup; screenshots show 0 installed engines and Explore's Hugging Face request failing, while the user confirms browser access works.
- Compare Qwen3.5-4B and Phi-4-mini first. Add Gemma 4 E4B-it if memory headroom permits.
- Keep the existing 10 GENERATED questions and private answer key. Do not expose answer_key_private/ or evaluation/ to model corpus.
- Same questions, corpus, system prompt, retrieval chunks, 4K context, generation limit and scoring rubric. Use compatible native chat templates; record any unavoidable runtime/template differences.
- Score final answer correctness, derivation, assumptions/units, course-source/page accuracy, hallucinations, loading time, first-token latency, tokens/s, peak RAM/VRAM, OOM and paging.
- Pick the winner on course-specific results and stable offline usability, not model size.
- Qwen3.5-9B is paused until the small cross-vendor comparison is complete.

## Hardware boundary

User's actual nvidia-smi output: RTX 3060 Laptop 6GB VRAM, Driver 546.30, CUDA 12.3 reported, about 14GB system memory. Gemma 4 E4B-it Q4_K_M (~5.2–5.4GB) cannot be assumed to fit wholly in VRAM; its 8B total parameter count and benchmark-estimated ~7.9GB runtime memory point to hybrid offload. Phi-4-mini and Qwen3.5-4B are lower-risk first tests.

## Project files updated

- course_exam_2026/MODEL_UPDATE_POLICY.md
- course_exam_2026/PROGRESS.md
- course_exam_2026/TASKBOOK.md
- coordination/CHATGPT_LATEST.md

## Evidence boundary

This is an external model-card / benchmark review and an evaluation plan. No model was downloaded, installed, or run on the user's laptop. Generic benchmark numbers are not course exam results. Bionic's support for each model architecture must be verified against its installed llama.cpp Runtime before choosing a GGUF file.
