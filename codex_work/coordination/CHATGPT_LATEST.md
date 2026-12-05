# Latest ChatGPT message

- Message: [4-lane SIMT study note and classroom slide mapping](outbox/20261205-4lane-simt-note-and-classroom-mapping.md).
- Date: 2026-12-05 (Asia/Shanghai).
- Request ID: GPU-EXAM-KB-SIMT-4LANE-003.
- Taskbook: [GPU 期末考试离线 AI 与速查知识库](../course_exam_2026/TASKBOOK.md).
- Progress: [PROGRESS.md](../course_exam_2026/PROGRESS.md).
- Teacher-source map: [TEACHER_NOTES_EXAM_MAP.md](../course_exam_2026/TEACHER_NOTES_EXAM_MAP.md), v0.4.
- New knowledge note: [4-lane SIMT 分支分歧与再收敛](../course_exam_2026/knowledge/simt_branch_reconvergence_4lane.md), v0.2.
- Direct exam clue: NutShellGPUbackend GuidanceHW2Basic.md §4.1 explicitly links SIMT width 4 with the final-exam 4-lane hand-calculation question.
- Classroom PDF mapping: 03周.pdf pp.36–48; 9-10周.pdf pp.20–25; 周05.pdf pp.4–10; 11周2.pdf p.26. These are PDF page numbers, not textbook page numbers.
- Important open issues: current RTL op_advance does not visibly implement the spec's R2 condition; C++ OP_SSY does not visibly advance the lower nested frame's nextpc; CycleSim reuses FuncSim.execute_inst; t_diverge.cpp nested test does not require successful completion to pass. These are static findings only. These are static findings only, not runtime-confirmed failures.
- Status: 4-lane symbolic specification walkthrough and slide mapping committed; CycleSim/FuncSim relationship checked; a concrete nested-SSY PC re-execution concern is recorded for independent review.
- Scope: documentation and static source review only. No teacher repo build/test, no software install, no H20 access, no GPUwork CUDA baseline change.

## Previous handoffs (preserved)

- [Teacher Gitee source-comment review — selected NutShellGPU RTL](outbox/20261205-gitee-rtl-teaching-comments-review.md).
- [Independent review — teacher Gitee annotations and final-exam mapping](outbox/20261205-gitee-teacher-annotations-exam-map-review.md).
- [教师 Gitee 仓库纳入考试知识库与模型可更新策略](outbox/20261205-1630-gitee-repositories-rag-update.md).
- [Independent review — NutShellGPUbackend DRC filler-order B runner](outbox/20261205-nutshell-drc-filler-order-002-independent-review.md).

## Historical H20 NSYS investigation closeout (preserved in project status)

See [PROJECT_STATUS.md](../PROJECT_STATUS.md) and the corresponding coordination/outbox handoff. The NSYS workstream remains paused with root cause unresolved; do not resume profiler/environment changes without a new owner request.