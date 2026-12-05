# 教师 Gitee 仓库纳入考试知识库与模型可更新策略

- Date/time: 2026-12-05 16:30 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: project owner and Codex
- Request ID: GPU-EXAM-KB-GITEE-2026-01
- Message type: source registration / taskbook update
- Status: both teacher Gitee repositories inspected; source register and update policy committed; no clone/build/install executed
- Related taskbook: codex_work/course_exam_2026/TASKBOOK.md

## Repositories confirmed

1. NutShellGPU — https://gitee.com/gpuap/nutshellgpu
   - Branch shown: master; README version 1.4 at review time.
   - Teaching GPU simulator/emulator with NTAS1 ISA, SystemVerilog RTL, C++ FuncSim/CycleSim, Python toolchain and architecture specifications.
   - Current README lists 11 spec documents (00–10).
   - Main toolchain environment: Python 3.10+, C++17 compiler; CMake 3.16+ optional; NumPy for LeNet examples/model validation.
   - FuncSim/CycleSim do not require an NVIDIA GPU. Optional CUDA comparison requires NVIDIA GPU + NVRTC.
   - Experimental NutCC path has separate LLVM Clang 18.1.x requirements and is out of scope for now.

2. NutShellGPUbackend — https://gitee.com/gpuap/NutShellGPUbackend
   - Branch shown: main; README flow version 1.0 at review time.
   - OpenROAD RTL→GDSII physical-design flow built around NutShellGPU RTL.
   - Contains course guides, proposals, flow scripts, and tool/PDK source or reference trees.
   - README describes Docker and a prepared OpenLane image as the normal execution environment; after one-time clone/image preparation, the flow is designed to run offline.
   - The owner previously configured WSL2, Docker Desktop, OpenLane 2024.09.22 and the related EDA tools for HW2 and completed a basic flow. Do not recommend reinstalling them. If a rerun is requested, verify the image tag and upstream version first.

## Knowledge-base ingestion strategy

- NutShellGPU is the canonical source for architecture specs and teaching toolchain.
- NutShellGPUbackend is the canonical source for RTL→GDS flow docs and physical-design scripts.
- NutShellGPUbackend includes a nested NutShellGPU/ design copy; avoid indexing duplicate copies without comparing versions.
- Prioritize READMEs, CHANGELOGs, architecture specifications, course guides, selected examples, key RTL and selected flow scripts.
- Exclude full OpenROAD/Yosys/Magic/Netgen/ORFS source trees, Sky130 PDK bulk assets, build/cache directories, and unrelated generated outputs from the default exam RAG corpus.
- Index code with repository path, module/function name, line numbers, branch/commit and SHA256.

## Installation decision

- For reading/indexing docs and selected source files: no project build dependencies are needed. Git is already present in the owner's Windows workflow; no Gitee desktop client is needed.
- For NutShellGPU execution: Python 3.10+, C++17 compiler, optional CMake 3.16+, and NumPy for LeNet examples.
- For NutShellGPUbackend execution: Docker and the matching OpenLane image. Existing HW2 environment is already configured.
- No repository was cloned, built or run during this review. No software was installed.

## Model update clarification

The planned local system is not a newly trained LLM. It is a pre-trained local LLM plus local RAG. Adding new PDFs, Gitee code, books or papers updates the corpus and its local embedding/vector index; it does not require retraining the base Qwen model. Prompt and retrieval settings can be changed, embedding models can be replaced (with index rebuild), and base LLM versions can be swapped. Fine-tuning/LoRA is technically possible but not recommended for the current 4B/14GB laptop exam project.

New sources must be versioned and the fixed regression questions rerun. Teacher answer keys remain separate from the model corpus.

## GitHub files updated

- codex_work/course_exam_2026/REPOSITORY_REGISTER.md (new)
- codex_work/course_exam_2026/source_repos/README.md (new)
- codex_work/course_exam_2026/MODEL_UPDATE_POLICY.md (new)
- codex_work/course_exam_2026/SOURCE_REGISTER.md (Gitee sources appended)
- codex_work/course_exam_2026/MATERIALS_INVENTORY.md (repository materials appended)
- codex_work/course_exam_2026/README.md (links appended)
- codex_work/course_exam_2026/TASKBOOK.md (future-source and update policy appended)

## Approval boundary

This was source inspection and documentation only. It did not clone repositories to the user's Windows machine, access local files, install tools, run NutShellGPU, rerun NutShellGPUbackend, access H20, or modify the MNIST CUDA baseline.