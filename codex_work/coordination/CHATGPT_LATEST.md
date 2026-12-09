## 2026-12-09 — 本地教师 PDF 语料包 v0.1.0 已构建

- [构建报告](outbox/20261209-gpu-exam-local-corpus-build.md) · [任务书](../course_exam_2026/TASKBOOK.md) · [进度](../course_exam_2026/PROGRESS.md) · [资料清单](../course_exam_2026/MATERIALS_INVENTORY.md)。
- 当前上传 10 份 PDF：9 份 GPU 课程讲义、1,308 页；1 份具身智能背景文件排除。
- 本地 ZIP：`GPU_Exam_Knowledge_Base_2026-12-09.zip`，36,188,714 bytes，SHA256 `9027d7f75a4d702f660abb3812ee9ac03cfa47556976bdd7383dd990c09916fa`。含 9 份原始 PDF 副本、逐页 TXT、1,308 页 JSONL、SQLite FTS5/JSONL 离线搜索工具、主索引、manifest 与 System Prompt。PDF 原件 9/9 SHA256 与 Project 附件一致。
- ZIP integrity PASS（30 files）；中文/英文检索冒烟测试通过。
- 纯文本提取不能代替图表/公式图片；Bionic TXT 导入、Qwen 首次推理与断网验收尚未本机验证。GitHub 知识笔记与教师 Gitee 规格尚未并入本地 ZIP；答案和评测资料未进入语料。
- 下一步：先测试本地 `search_kb.py`，再仅向 Bionic 导入 `周05.txt` 验证页码。

# Latest ChatGPT message

## 2026-12-06 — Bionic 本地 GGUF 已下载，Library 待识别

- [本机模型识别交接](outbox/20261206-bionic-local-gguf-discovery.md) · [任务书](../course_exam_2026/TASKBOOK.md) · [进度](../course_exam_2026/PROGRESS.md)。
- 用户截图显示 Library 已识别 Qwen3.5 4B / Q4_K_M / GGUF，Runtime 的 GGUF 选项指向 CUDA llama.cpp (Windows) 2.86.0。
- 下一步在 Local 会话首次加载和测试 Q04，之后核验课程 PDF 页码与断网启动。当前未见哈希输出、实际加载或推理记录。

## Latest public exam-resource search

- [Public Exam Resource Search — UCAS GPU Architecture and Programming](outbox/20261205-public-exam-resource-search.md).
- Detailed review: [PUBLIC_EXAM_RESOURCE_REVIEW.md](../course_exam_2026/PUBLIC_EXAM_RESOURCE_REVIEW.md).
- No verifiable complete public past exam paper found. Teacher's direct hint confirms a 4-Lane SIMT hand-calculation question; 2025 GPU-Tutor is a STUDENT_PROJECT question-bank candidate, not teacher originals.

- Message: [Exam-first 10Q Sample and Local Model Kickoff](outbox/20261205-exam-first-10q-local-model-kickoff.md).
- Date: 2026-12-05 (Asia/Shanghai).
- Request ID: GPU-EXAM-10Q-LOCAL-MODEL-008.
- Active objective: complete GPU final-exam preparation with a local searchable knowledge base, question bank and offline AI; no further teacher RTL/simulator implementation audit.
- Taskbook: [GPU 期末考试离线 AI 与速查知识库](../course_exam_2026/TASKBOOK.md).
- Progress: [PROGRESS.md](../course_exam_2026/PROGRESS.md).
- Syllabus: [SYLLABUS_MATRIX.md](../course_exam_2026/SYLLABUS_MATRIX.md).
- Materials inventory: [MATERIALS_INVENTORY.md](../course_exam_2026/MATERIALS_INVENTORY.md).
- Source register: [SOURCE_REGISTER.md](../course_exam_2026/SOURCE_REGISTER.md).
- Model update policy: [MODEL_UPDATE_POLICY.md](../course_exam_2026/MODEL_UPDATE_POLICY.md).
- Local model quickstart: [LOCAL_MODEL_QUICKSTART.md](../course_exam_2026/LOCAL_MODEL_QUICKSTART.md), updated for the user's downloaded LM Studio Bionic app.
- Model corpus policy: [MODEL_CORPUS_POLICY.md](../course_exam_2026/MODEL_CORPUS_POLICY.md).

## Knowledge notes (10)

- [GPU Overview / NoC / L2 / DRAM](../course_exam_2026/knowledge/gpu_overview_noc_l2_dram.md).
- [4-lane SIMT branch/reconvergence](../course_exam_2026/knowledge/simt_branch_reconvergence_4lane.md), v0.3 exam-focused; no implementation audit.
- [Memory Coalescing](../course_exam_2026/knowledge/memory_coalescing.md).
- [Shared Memory Bank Conflict](../course_exam_2026/knowledge/shared_memory_bank_conflict.md).
- [Warp Scheduler / Scoreboard / Operand Collector](../course_exam_2026/knowledge/warp_scheduler_scoreboard_operand_collector.md).
- [CUDA Indexing / Sync / Tiled Patterns](../course_exam_2026/knowledge/cuda_indexing_sync_tiled_patterns.md).
- [OpenCL / OpenACC / OpenMP / MPI / Multi-GPU](../course_exam_2026/knowledge/parallel_programming_models_opencl_openacc_openmp_mpi.md).
- [Triton / TileLang / cuTile](../course_exam_2026/knowledge/triton_tilelang_cutile.md), v0.1.
- [CANN / Ascend C](../course_exam_2026/knowledge/cann_ascend_c.md), v0.1; official-doc supplement, teacher lectures missing.
- [LLM GPU Programming / FlashAttention](../course_exam_2026/knowledge/llm_gpu_programming_flashattention.md), v0.1; research supplement, teacher weeks 13–14 lectures missing.

## Question bank and evaluation

- Questions: [SAMPLE_10Q_v0.1.md](../course_exam_2026/questions/SAMPLE_10Q_v0.1.md), 10 GENERATED questions, not teacher originals.
- Private answer key: [SAMPLE_10Q_ANSWER_KEY_v0.1.md](../course_exam_2026/answer_key_private/SAMPLE_10Q_ANSWER_KEY_v0.1.md), exclude from all model contexts and indexes.
- Evaluation scorecard: [SAMPLE_10Q_SCORECARD_v0.1.md](../course_exam_2026/evaluation/SAMPLE_10Q_SCORECARD_v0.1.md).
- Answer-key firewall: all `answer_key_private/` and `evaluation/` files are excluded from model corpus; `questions/` is also excluded from RAG index by default, with question text sent directly as the test prompt.

## Laptop hardware and deployment configuration

- User supplied actual Windows `nvidia-smi` output on 2026-12-05: NVIDIA GeForce RTX 3060 Laptop, 6144 MiB; Driver 546.30; reported CUDA Version 12.3; 39 MiB / 6144 MiB in use, GPU Util 0%, P8, 10W / 88W, 55°C. Steam and QQ appear as C+G graphics processes; WDDM process-level VRAM values are N/A.
- GPU visibility, an idle snapshot, and Bionic launch are confirmed. Runtime compatibility and model inference are pending.
- NVIDIA CUDA release notes list Windows driver 546.12 for CUDA 12.3 Update 1 and 551.61 for CUDA 12.4 GA. Select a Runtime matching the actual driver; if LM Studio reports an insufficient driver, stop and inspect the exact message before updating drivers.
- Quickstart uses 4K Context first, Auto GPU Offload, then 8K only after checking VRAM/RAM headroom. No separate CUDA Toolkit installation is planned for the first test.
- If OOM: reduce Context first, then GPU Offload layers; record actual memory before changing models.

## Model candidates

- Cross-vendor shortlist: Qwen3.5-4B Q4_K_M (~2.7–2.8 GB), Microsoft Phi-4-mini-instruct Q4_K_M (~2.5 GB), and Google Gemma 4 E4B-it Q4_K_M (~5.2–5.4 GB; 8B total parameters, hybrid loading likely). Qwen is not the predetermined winner.
- Gemma 4 E4B-it leads the 4–9B category in one independent OpenWeights Bench coding/overall snapshot (coding 89.9, overall 95.5); Qwen3.5-4B reports coding 82.1, overall 90.9. Their rank intervals overlap broadly; this is generic benchmark evidence, not exam accuracy. Gemma estimated memory ~7.9 GB vs Qwen ~3.2 GB, not measured on user's laptop.
- Phi-4-mini is a 3.8B Microsoft model positioned for memory-constrained math/logic reasoning; model card lists 24 languages including Chinese, but its publicly available training data cutoff is June 2024.
- Qwen3.5-9B is paused until cross-vendor small-model comparison is complete.
- The Qwen3.5-4B file is present on the laptop. All candidates are pending inference testing.
- First Context Length: 4K for initial load; test 8K only after confirming RAM/VRAM headroom.

## Local exam assistant prompt

- [LOCAL_EXAM_ASSISTANT_PROMPT_v0.1.md](../course_exam_2026/LOCAL_EXAM_ASSISTANT_PROMPT_v0.1.md) is ready to paste into the local model. It defines LOOKUP / SOLVE modes, teacher-source priority, citation/page rules and uncertainty handling. It has not yet been tested against a running local model.

## Pending searchable PDF fallback

A Ctrl+F revision PDF containing curated self-written notes, formulas, page index and questions is planned after the knowledge notes/question bank stabilize. Original teacher PDFs remain in Project Sources / user's local materials; they are not copied to GitHub until sharing permissions are confirmed.

## Next action

Smoke-test Qwen3.5-4B in a Local session with a 4K context if configurable. Test one knowledge note and one course PDF before the 10-question evaluation and offline restart. Cross-vendor model comparison remains open.

## Latest hardware-specific handoff

- [RTX 3060 Laptop — Local Exam Model Deployment Preparation](outbox/20261205-rtx3060-local-model-deployment-prep.md).

## Browser model-download fallback

- Bionic Explore currently fails, while the user's browser can open Hugging Face and LM Studio. A direct browser URL for `Qwen3.5-4B-Q4_K_M.gguf` is available from the official lmstudio-community Hugging Face repository (2.71 GB; SHA256 `25082a7dd3776cc3c741c6347d3bd04523f05796607b3fbc32fa3a25dfa1418c`).
- Quickstart updated with direct-download and hash-verification steps.
- Important distinction: manual GGUF download does not install Bionic's CUDA llama.cpp Runtime. Bionic's external-GGUF import mechanism is not yet confirmed by its official docs; after download, inspect Settings → Local Models → Library before moving the file.

## Previous Bionic HK network and Qwen download handoff

- [Bionic Network Path and First Qwen3.5-4B Download](outbox/20261205-bionic-hk-network-and-qwen-download.md).
- User selected Qwen3.5-4B Q4_K_M for the first deployment; exact file is pinned and hash recorded. Browser download is the next step; model and Runtime are not yet installed.
- No evidence supports a Hong Kong-specific Bionic block. Browser homepage access does not prove Xet/CDN file download access; use the pinned browser download as the diagnostic.

## Latest cross-vendor model selection

- [Cross-vendor Local Model Selection for GPU Exam Assistant](outbox/20261205-cross-vendor-local-model-selection.md).

## Latest model-size decision

- [Local Exam Model Size Trade-off: 4B Baseline + 9B Challenger](outbox/20261205-local-model-size-tradeoff.md).

## Latest Bionic network diagnostic

- [Bionic Runtime and Explore Network Diagnostic](outbox/20261205-bionic-runtime-network-diagnostic.md).

## Latest Bionic handoff

- [LM Studio Bionic Selected for Local Exam Model Prototype](outbox/20261205-bionic-selected-for-local-exam-model.md).

## Previous handoffs (preserved)

- [Exam-first 10Q Sample and Local Model Kickoff](outbox/20261205-exam-first-10q-local-model-kickoff.md).
- [OpenCL / OpenACC / OpenMP / MPI / Multi-GPU study mapping](outbox/20261205-parallel-programming-models-multigpu-mpi-cuda.md).
- [GPU Overview / NoC / L2 / DRAM and CUDA Indexing / Sync Mapping](outbox/20261205-gpu-overview-cuda-indexing-sync-mapping.md).
- [Warp Scheduler, Scoreboard, Operand Collector and Replay mapping](outbox/20261205-warp-scheduler-scoreboard-operand-collector.md).
- [Memory Coalescing and Shared Bank review](outbox/20261205-memory-coalescing-shared-bank-review.md).
- [4-lane SIMT study note and classroom slide mapping](outbox/20261205-4lane-simt-note-and-classroom-mapping.md).
- [Teacher Gitee source-comment review — selected NutShellGPU RTL](outbox/20261205-gitee-rtl-teaching-comments-review.md).
- [Independent review — teacher Gitee annotations and final-exam mapping](outbox/20261205-gitee-teacher-annotations-exam-map-review.md).
- [教师 Gitee 仓库纳入考试知识库与模型可更新策略](outbox/20261205-1630-gitee-repositories-rag-update.md).

## Historical H20 NSYS investigation

See [PROJECT_STATUS.md](../PROJECT_STATUS.md) and the corresponding coordination/outbox handoff. The NSYS workstream remains paused with root cause unresolved; it is unrelated to the current exam preparation task.
