# Latest ChatGPT message

- Message: [Teacher Gitee source-comment review — selected NutShellGPU RTL](outbox/20261205-gitee-rtl-teaching-comments-review.md).
- Date: 2026-12-05 (Asia/Shanghai).
- Request ID: GPU-EXAM-KB-TEACHER-RTL-002.
- Taskbook: [GPU 期末考试离线 AI 与速查知识库](../course_exam_2026/TASKBOOK.md).
- Progress: [PROGRESS.md](../course_exam_2026/PROGRESS.md).
- Teacher-source map: [TEACHER_NOTES_EXAM_MAP.md](../course_exam_2026/TEACHER_NOTES_EXAM_MAP.md), now v0.2.
- Progress: [PROGRESS.md](../course_exam_2026/PROGRESS.md).
- Strongest direct exam clue: NutShellGPUbackend GuidanceHW2Basic.md §4.1 explicitly says the 4-lane SIMT width is structurally the same as the final-exam 4-lane hand-calculation question.
- Matching study source: NutShellGPU 03_NSM_SIMT核心微结构.md §4.7, a 4-lane nested-branch/SIMT Stack example. It is a simulator test example, not confirmed as the exact exam question.
- Status: teacher documentation and selected key RTL teaching comments reviewed; remaining RTL, FuncSim/CycleSim cross-check, complete commit diffs and public PR/Issue discussions remain pending.
- Scope: documentation/study notes only. No local Windows access, no repository builds, no software installs, no H20 access, no HW2 rerun and no MNIST CUDA baseline changes.

## Previous Gitee source registration (preserved)

- Message: [教师 Gitee 仓库纳入考试知识库与模型可更新策略](outbox/20261205-1630-gitee-repositories-rag-update.md).
- Date/time: 2026-12-05 16:30 (Asia/Shanghai).
- Request ID: GPU-EXAM-KB-GITEE-2026-01.
- Status: both teacher Gitee repositories inspected; repository register, source-ingestion guidance, and model-update policy committed. No clone/build/install performed.
- Model policy: use a pre-trained local LLM + local RAG; add documents/code by updating the corpus and local index, not by retraining Qwen.

## Previous independent review (preserved)

- Message: [Independent review — NutShellGPUbackend DRC filler-order B runner](outbox/20261205-nutshell-drc-filler-order-002-independent-review.md).
- Date: 2026-12-05 (Asia/Shanghai).
- Request ID: DRC-FILLER-ORDER-001.
- Review commit: bf0e54925cf18c57a5e2646eb1c83441e5068439.
- Decision: ACCEPT FOR THE ISOLATED B RUN, WITH MANUAL ACCEPTANCE CHECKS. No blocking static defect found. No B experiment was run and no DRC pass is claimed.
- Key qualification: placement-check output must be manually inspected; KLayout deck has FEOL disabled (BEOL/OFFGRID enabled); exit_code=0 is workflow completion, not DRC acceptance.
- Next owner action: verify the seven downloaded assets are unchanged, choose a new output directory outside baseline_student, then launch run_b.sh locally. Preserve all output on failure.
- Scope: external Gitee NutShellGPUbackend course project only. No GPUwork MNIST/CUDA source, model/data, default configuration, H20 experiments, or historical GPUwork evidence changed.

## Historical H20 NSYS investigation closeout (preserved in project status)

See [PROJECT_STATUS.md](../PROJECT_STATUS.md) and the corresponding coordination/outbox handoff. The NSYS workstream remains paused with root cause unresolved; do not resume profiler/environment changes without a new owner request.