# Memory Coalescing and Shared Memory Bank review

- Date: 2026-12-05 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Request ID: GPU-EXAM-KB-MEMORY-004
- Status: classroom page mapping and teacher Gitee comparison completed for first pass; two source wording/mapping ambiguities recorded.

## Course PDFs reopened

- 周05.pdf PDF pp.32–40:
  - p.32 DRAM Burst — A System View
  - p.33 Coalesced Loads
  - p.34 Un-coalesced Loads
  - p.35 How to judge coalesced access
  - p.36 2D C Array in Linear Memory Space
  - pp.38–39 matrix multiply access: B coalesced, A not coalesced
  - p.40 input tile loading
- 03周.pdf PDF pp.96–98: Shared Memory overview, bank rule text, no-conflict/two-way-conflict diagram.
- 03周.pdf PDF pp.53–55: Operand Collector and Register File Bank Conflict, a different resource from Shared Memory Bank Conflict.

These are PDF page numbers, not textbook page numbers.

## Teacher Gitee sources

- NutShellGPU / NutShellGPU_spec/04_存储系统微结构.md §2: 32 banks × 32 bit; bank=(shared byte address/4) mod32; different addresses in same bank conflict; same-address read broadcast/multicast; conflict replay.
- NutShellGPU / NutShellGPU_spec/04_存储系统微结构.md §3: per-lane requests normalized into 32B sectors, grouped by (space,sector), then associated with 128B lines (line=sector>>2); model-specific one-line/four-sector organization.
- NutShellGPU / GuidanceHW1Basic.md §4.4/§4.7: NCHW/OIHW convolution reference mapping, coalescing/Shared Tiling optimization hints, and one-variable-at-a-time tuning guidance.
- NutShellGPU / examples/tiny_lenet/kernels.cu: reference mapping confirms ox=t%H is the fastest-changing coordinate.

## Two source ambiguities preserved

1. 03周.pdf p.97 text says multiple threads accessing the same bank and same memory address cause a bank conflict and serialize. NutShellGPU 04册 §2.2 and NVIDIA CUDA Programming Guide 2.3.4.2 state that same-address reads are broadcast; bank conflicts arise from different addresses in the same bank. Same-address stores have separate semantics. The PPT text is preserved verbatim as a source discrepancy, not silently corrected.
2. HW1 Guidance §4.7 says coalescing should make threads adjacent “按 co 维度相邻”. But §4.4 and the tiny_lenet reference kernel decode t to (n,co,oy,ox) with ox fastest. Under NCHW/OIHW, adjacent ox makes input/output positions contiguous for fixed co, while adjacent co changes output stride and weight address stride. This is recorded as an ambiguity, not a definitive claim that the teacher is wrong.

## Current CUDA documentation cross-check

- CUDA Best Practices Guide 10.2.1: for compute capability 6.0+, global accesses are counted in 32-byte transactions needed to service the Warp; older specific cases may use 128-byte aligned segments.
- CUDA Programming Guide 2.3.4.2: same-address Shared reads broadcast; different elements in the same bank cause conflict; write same-address behavior differs from NutShellGPU's deterministic simulator rule.

Do not conflate:
- course DRAM Burst Section model;
- NutShellGPU 32B sector / 128B line model;
- NVIDIA compute-capability-specific 32B transaction rules.

## Knowledge notes created/updated

- Updated: codex_work/course_exam_2026/knowledge/memory_coalescing.md v0.2.
- New: codex_work/course_exam_2026/knowledge/shared_memory_bank_conflict.md v0.1.

## GitHub documents updated

- TEACHER_NOTES_EXAM_MAP.md → v0.5, §14 added.
- PROGRESS.md.
- TASKBOOK.md.
- SYLLABUS_MATRIX.md.
- MATERIALS_INVENTORY.md.
- README.md.

## Exam relevance classification

- Memory Coalescing: high relevance by lecture coverage, syllabus domain and HW1 optimization emphasis; no explicit direct final-exam statement found in the reviewed teacher repositories.
- Shared Memory Bank Conflict: high relevance by lecture and architecture specification; p.97 wording needs clarification.
- Register File Bank Conflict: high relevance, but must be separated from Shared Memory Bank Conflict.

## Next

1. Continue mapping Warp Scheduling, Scoreboard, Operand Collector and Instruction Replay to exact classroom PDF pages and teacher Gitee files.
2. Keep SIMT nested SSY/R2 implementation questions open for independent review; no code execution or patching without authorization.
3. Preserve the two source ambiguities until clarified; do not silently rewrite teacher materials.
4. Add teacher exercises/answer keys only after source collection is complete.

## Execution boundary

This work read Project PDFs, public Gitee sources and official NVIDIA documentation; only study notes and private GPUwork documentation were updated. No teacher repository was cloned or built, no tests were run, no software was installed, no H20 access was used, and no source code or original course materials were modified.