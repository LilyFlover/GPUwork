# GPU Exam-first 10Q Sample and Local Model Kickoff

- Date: 2026-12-05 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: Project Owner
- Request ID: GPU-EXAM-10Q-LOCAL-MODEL-008
- Status: 10-question GENERATED sample, private answer key, evaluation scorecard and local model runbook committed. No local installation or model inference has been performed.

## 1. Scope correction

The active objective is **finish the GPU course final exam preparation**, with two core deliverables:

1. A useful, searchable question bank and revision knowledge base.
2. A local AI model that can answer questions from local course material while offline.

Teacher RTL / simulator implementation review, bug fixing, and GPU engineering debugging are not current deliverables. Historical review notes remain archived, but the SIMT study note v0.3 now contains only exam-oriented concepts and hand-calculation rules.

## 2. Project Sources inventory

Current conversation Project Sources include eight course-relevant PDFs:
- 02周-2026秋.pdf
- 03周.pdf
- 04周.pdf
- 周05.pdf
- 9-10周.pdf
- 周07.pdf
- 周08.pdf
- 11周2.pdf

01-背景介绍.pdf is an embodied-intelligence introduction and is not included in this GPU course corpus.

Still missing:
- CUDA programming lesson 5;
- teacher CANN lectures for weeks 11–12;
- original NVIDIA large-model GPU programming lectures for weeks 13–14;
- week-15 review material;
- teacher exercises, answer keys and historical exam papers if available.

The syllabus in 02周-2026秋.pdf pp.5–6 includes GPU architecture, CUDA, Tile programming, CANN, large-model GPU programming and final review; pp.18–19 confirms the week-16, paper-based, open-book exam. The user separately reports that local AI is permitted and network access is prohibited during the exam.

## 3. Knowledge notes

Ten knowledge notes are now indexed in knowledge/README.md:
1. GPU overview / NoC / L2 / DRAM.
2. 4-lane SIMT divergence and reconvergence (v0.3, exam-focused).
3. Memory Coalescing.
4. Shared Memory Bank Conflict.
5. Warp Scheduler / Scoreboard / Operand Collector.
6. CUDA Indexing / Synchronization / Tiled Patterns.
7. OpenCL / OpenACC / OpenMP / MPI / Multi-GPU.
8. Triton / TileLang / cuTile (new v0.1).
9. CANN / Ascend C (new v0.1; Huawei official docs supplement, not teacher lecture).
10. LLM GPU programming / FlashAttention (new v0.1; NeurIPS paper supplement, not teacher weeks 13–14 lecture).

Source boundaries are explicit: teacher slides determine classroom scope; official docs and research fill missing weeks but are marked as external supplements.

## 4. Question bank and answer separation

Created:
- `codex_work/course_exam_2026/questions/SAMPLE_10Q_v0.1.md`: 10 GENERATED questions across 10 knowledge domains.
- `codex_work/course_exam_2026/answer_key_private/SAMPLE_10Q_ANSWER_KEY_v0.1.md`: independent scoring answer key.
- `codex_work/course_exam_2026/evaluation/SAMPLE_10Q_SCORECARD_v0.1.md`: Bare / Manual-page / Auto-RAG scorecard.
- `codex_work/course_exam_2026/MODEL_CORPUS_POLICY.md`: corpus allowlist and exclusion rules.
- `codex_work/course_exam_2026/answer_key_private/README.md`: answer-key firewall reminder.

All 10 questions are marked GENERATED, not teacher originals or exam predictions. The answer key and evaluation results must never enter the model corpus. An explicit allowlist is required; do not ingest the whole directory indiscriminately.

## 5. Model candidates verified online

First candidate:
- Qwen3.5-4B Q4_K_M from `lmstudio-community/Qwen3.5-4B-GGUF`.
- Approximate weight file size: 2.71 GB.
- LM Studio model page: https://lmstudio.ai/models/qwen/qwen3.5-4b
- GGUF source: https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF

Comparison candidate:
- Qwen3-4B-Instruct-2507 Q4_K_M.
- Approximate weight file size: 2.5 GB.
- LM Studio model page: https://lmstudio.ai/models/qwen/qwen3-4b-2507

These candidates exist in online catalogs; neither has been downloaded or run on the user's Windows laptop. Model weights are not total runtime memory. Begin with 8K context and record RAM, load time, first-token latency and generation speed. Do not assume a dedicated GPU is available; let LM Studio detect the available backend.

LM Studio offline docs confirm local chat, document RAG and localhost serving can work offline after required model/runtime files are downloaded. Searching/downloading models and runtimes requires network. Built-in RAG page citation accuracy remains to be tested.

## 6. Local deployment runbook

Created:
- `codex_work/course_exam_2026/LOCAL_MODEL_QUICKSTART.md`

The first local task is intentionally small:
1. Install LM Studio on Windows.
2. Download Qwen3.5-4B Q4_K_M and the needed Runtime.
3. Set Context Length to 8K.
4. Run three smoke prompts.
5. Test one knowledge note and one course PDF with Chat with Documents.
6. Only then decide whether a custom local page-indexed RAG tool is necessary.
7. Download Qwen3-4B-Instruct-2507 only if the first model's resource use or answer quality warrants comparison.

No Python framework, vector database, CUDA Toolkit or GPU SDK is required for this first step.

## 7. Three-pass evaluation

For each of the same 10 questions:
- Bare: question only, no documents.
- Manual-page: question plus correct source pages.
- Auto-RAG: question only; local retrieval finds sources.

Keep model, prompt, context, sampling parameters and max output fixed. Compare technical correctness and reasoning; separately score source/page accuracy and retrieval hit. The private answer key is used only by the human scorer.

## 8. GitHub updates

- Updated: TASKBOOK.md.
- Rewrote: PROGRESS.md to reflect the exam-first objective.
- Updated: README.md.
- Updated: SYLLABUS_MATRIX.md, MATERIALS_INVENTORY.md, SOURCE_REGISTER.md.
- Updated: MODEL_UPDATE_POLICY.md with exact local model candidates and deployment sequence.
- Updated: knowledge/README.md.
- Added: three knowledge notes, 10-question sample, private answer key, scorecard, corpus policy, local model quickstart.

## 9. Next action

The project is ready for the user's Windows machine. The next user action is to install LM Studio and download Qwen3.5-4B Q4_K_M plus its Runtime, then report whether it loads and the rough memory/latency. Only after this local smoke test should we implement custom RAG or download the comparison model.

## 10. Execution boundary

This handoff records Project Source reading, online official-document/model-catalog research, and GitHub documentation writes only. No software was installed, no model was downloaded or run, no local Windows filesystem was accessed, no teacher code was built or modified, and no H20 access was used.
