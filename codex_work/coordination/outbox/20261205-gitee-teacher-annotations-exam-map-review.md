# Independent review — teacher Gitee annotations and final-exam mapping

- Date: 2026-12-05 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Request ID: GPU-EXAM-KB-TEACHER-NOTES-001
- Scope: teacher-facing Gitee documents and selected NutShellGPU architecture specifications
- Status: first document-review pass complete; source-code comments, complete commit diffs, and all visible PR/Issue discussions remain pending.

## Finding with strongest evidence

NutShellGPUbackend / GuidanceHW2Basic.md §4.1 explicitly describes RTL_NUM_LANES=4 as matching the final-exam 4-lane hand-calculation question. This is the strongest direct exam hint found in the two repositories.

NutShellGPU / NutShellGPU_spec/03_NSM_SIMT核心微结构.md §4.7 contains a 4-lane nested-branch SIMT Stack example with active masks and reconvergence. It is highly relevant practice material, but the specification calls it a simulator test, not an identified exam question.

The HW2 project parameter SIMT_STACK_DEPTH=8 is an assignment setting, not evidence that the final exam uses stack depth 8.

## Additional topics mapped

- NutShellGPU 01: Grid/CTA/Warp/Lane hierarchy, linear thread index, warp/lane mapping, CTA vs cross-CTA synchronization.
- NutShellGPU 03: Fetch/Issue/Operand Collector scheduling loops, SIMT Stack, round-robin Warp scheduling, Scoreboard, register dependencies, bank conflicts and stall/replay.
- NutShellGPU 04: Shared Memory bank mapping/conflict/broadcast and Global/Local coalescing with the NutShellGPU model's 32B sector / 128B line organization.
- NutShellGPU HW1 guidance: thread-index decoding, data layout, hand-written CUDA kernels, coalescing, Shared Memory tiling, loop unrolling, constant memory, vector loads, block size/occupancy and full-request timing. These are assignment emphases, not automatically final-exam requirements.
- NutShellGPUbackend HW2/README/experiment guide: RTL→GDS flow and profiling/report requirements. Classified as low-to-medium exam relevance because the current syllabus does not list OpenROAD commands or Sky130 physical-design parameters as core exam material.

## Important interpretation boundaries

- The 【F】 labels in NutShellGPU 03/04 indicate functional-simulator semantics, not exam-priority marks.
- NutShellGPU is a teaching architecture. Its specific clocks, NSM count, cache capacities, bank counts, transaction rules and simulator delays must not be generalized to every NVIDIA GPU.
- The Gitee repository short description says eight specification volumes, while the README and actual NutShellGPU_spec directory list volumes 00–10 (11 documents). The mismatch is recorded; do not silently erase it.
- GPU加速实施手册.md has a document header identifying it as teacher/TA internal, containing reference implementations/acceptance material, and saying it must not be in the student repository. It is excluded from the student exam corpus; only its own confidentiality label is recorded.

## Files created/updated

New:
- codex_work/course_exam_2026/TEACHER_NOTES_EXAM_MAP.md
- codex_work/course_exam_2026/PROGRESS.md

Updated:
- codex_work/course_exam_2026/TASKBOOK.md
- codex_work/course_exam_2026/README.md
- codex_work/course_exam_2026/REPOSITORY_REGISTER.md
- codex_work/course_exam_2026/SYLLABUS_MATRIX.md
- codex_work/course_exam_2026/MATERIALS_INVENTORY.md
- codex_work/course_exam_2026/SOURCE_REGISTER.md

## Next recommended work

1. Write a worked 4-lane SIMT branch-divergence/reconvergence note with a clearly labelled self-generated exercise, not an alleged teacher question.
2. Inspect the corresponding public RTL comments and selected commit diffs for SIMT Stack, Scoreboard, Operand Collector, memory coalescing and Shared Bank Conflict.
3. Map each concept to exact classroom PDF pages and the Gitee source section.
4. Only then freeze the 10-question sample and move to local LM Studio testing.

## Approval / safety boundary

This review read public Gitee documentation/specifications and wrote study notes to the private GPUwork GitHub project. It did not clone repositories to the owner's Windows machine, run or build either Gitee project, install software, access H20, modify HW2 outputs, or touch the MNIST CUDA baseline. The teacher-internal implementation manual was not added to the study corpus.