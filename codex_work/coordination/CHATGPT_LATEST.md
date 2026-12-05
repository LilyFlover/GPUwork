# Latest ChatGPT message

- Message: [Warp Scheduler, Scoreboard, Operand Collector and Replay mapping](outbox/20261205-warp-scheduler-scoreboard-operand-collector.md).
- Date: 2026-12-05 (Asia/Shanghai).
- Request ID: GPU-EXAM-KB-MICROARCH-005.
- Taskbook: [GPU 期末考试离线 AI 与速查知识库](../course_exam_2026/TASKBOOK.md).
- Progress: [PROGRESS.md](../course_exam_2026/PROGRESS.md).
- Teacher-source map: [TEACHER_NOTES_EXAM_MAP.md](../course_exam_2026/TEACHER_NOTES_EXAM_MAP.md), v0.6.
- Knowledge notes:
  - [4-lane SIMT branch/reconvergence](../course_exam_2026/knowledge/simt_branch_reconvergence_4lane.md), v0.2.
  - [Memory Coalescing](../course_exam_2026/knowledge/memory_coalescing.md), v0.2.
  - [Shared Memory Bank Conflict](../course_exam_2026/knowledge/shared_memory_bank_conflict.md), v0.1.
  - [Warp Scheduler / Scoreboard / Operand Collector](../course_exam_2026/knowledge/warp_scheduler_scoreboard_operand_collector.md), v0.1.
- Classroom PDF mapping:
  - SIMT: 03周.pdf pp.36–48; 9-10周.pdf pp.20–25; 周05.pdf pp.4–10; 11周2.pdf p.26.
  - Memory: 周05.pdf pp.32–40; Shared Memory: 03周.pdf pp.96–98.
  - Scheduler/Scoreboard/Collector/Replay: 03周.pdf pp.39–44, 49–50, 53–55; 9-10周.pdf pp.66–75, 91–104, 106–117, 141–145, 163, 182–190.
- Teacher-source discrepancies recorded:
  - 03周.pdf p.97 same-address Shared Bank wording conflicts with NutShellGPU 04册 §2.2 and NVIDIA broadcast semantics.
  - HW1 §4.7 “co dimension adjacent” wording does not directly match the §4.4/tiny_lenet ox-fastest reference mapping.
  - 03周.pdf p.53 depicts 4 Collector Units; current NutShellGPU spec/RTL uses 8.
- Open SIMT code-review items: RTL op_advance does not visibly implement spec R2; nested SSY lower-frame nextpc restoration remains a static concern; CycleSim reuses FuncSim.execute_inst; t_diverge.cpp nested test does not require successful completion to pass.
- Status: four knowledge notes and teacher/lecture mappings created; no teacher code run or modified.
- Next: map GPU overall architecture, NoC/L2/DRAM and CUDA kernel indexing/synchronization/parallel patterns; continue independent review of SIMT implementation concerns.

## Previous handoffs (preserved)

- [Memory Coalescing and Shared Memory Bank review](outbox/20261205-memory-coalescing-shared-bank-review.md).
- [4-lane SIMT study note and classroom slide mapping](outbox/20261205-4lane-simt-note-and-classroom-mapping.md).
- [Teacher Gitee source-comment review — selected NutShellGPU RTL](outbox/20261205-gitee-rtl-teaching-comments-review.md).
- [Independent review — teacher Gitee annotations and final-exam mapping](outbox/20261205-gitee-teacher-annotations-exam-map-review.md).
- [教师 Gitee 仓库纳入考试知识库与模型可更新策略](outbox/20261205-1630-gitee-repositories-rag-update.md).
- [Independent review — NutShellGPUbackend DRC filler-order B runner](outbox/20261205-nutshell-drc-filler-order-002-independent-review.md).

## Historical H20 NSYS investigation closeout (preserved in project status)

See [PROJECT_STATUS.md](../PROJECT_STATUS.md) and the corresponding coordination/outbox handoff. The NSYS workstream remains paused with root cause unresolved; do not resume profiler/environment changes without a new owner request.