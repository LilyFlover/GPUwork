# Latest ChatGPT message

- Message: [教师 Gitee 仓库纳入考试知识库与模型可更新策略](outbox/20261205-1630-gitee-repositories-rag-update.md).
- Date/time: 2026-12-05 16:30 (Asia/Shanghai).
- Request ID: GPU-EXAM-KB-GITEE-2026-01.
- Taskbook: [GPU 期末考试离线 AI 与速查知识库](../course_exam_2026/TASKBOOK.md).
- Status: both teacher Gitee repositories inspected; repository register, source-ingestion guidance, and model-update policy committed. No clone/build/install performed.
- Model policy: use a pre-trained local LLM + local RAG; add documents/code by updating the corpus and local index, not by retraining Qwen.
- Next: selectively ingest NutShellGPU architecture specs and relevant NutShellGPUbackend course docs/RTL; keep the backend's nested NutShellGPU copy deduplicated.
- Scope: documentation only; no Windows local access, no software installation, no HW2 rerun, no H20 access, and no MNIST CUDA baseline changes.

## Previous independent review (preserved)

- Message: [Independent review — NutShellGPUbackend DRC filler-order B runner](outbox/20261205-nutshell-drc-filler-order-002-independent-review.md).
- Date: 2026-12-05 (Asia/Shanghai).
- Request ID: DRC-FILLER-ORDER-001.
- Review commit: bf0e54925cf18c57a5e2646eb1c83441e5068439.
- Decision: ACCEPT FOR THE ISOLATED B RUN, WITH MANUAL ACCEPTANCE CHECKS. No blocking static defect found. No B experiment was run and no DRC pass is claimed.
- Key qualification: placement-check output must be manually inspected; KLayout deck has FEOL disabled (BEOL/OFFGRID enabled); exit_code=0 is workflow completion, not DRC acceptance.
- Next owner action: verify the seven downloaded assets are unchanged, choose a new output directory outside baseline_student, then launch run_b.sh locally. Preserve all output on failure.
- Scope: external Gitee NutShellGPUbackend course project only. No GPUwork MNIST/CUDA source, model/data, default configuration, H20 experiments, or historical GPUwork evidence changed.
