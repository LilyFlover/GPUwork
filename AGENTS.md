# AGENTS.md — GPUwork repository instructions

These instructions apply to every coding agent working in this repository. They are safety and research-integrity constraints, not a request to start an experiment.

## 1. Read the project state before acting

At the beginning of a task, read these files in order:

1. codex_work/PROJECT_STATUS.md — current state and non-negotiable invariants.
2. codex_work/RESEARCH_LOG.md — dated research decisions.
3. The relevant experiment handoff linked from PROJECT_STATUS.md.
4. README.md, REPORT.md, FINAL_VALIDATION.md, and COURSE_REQUIREMENTS.md when the task concerns interfaces, submission, validation, or course rules.
5. codex_work/phase_a_review/OPTIMIZATION_PLAN.md before revisiting the proposed Dense+Argmax optimization.

Do not rely on an old chat summary when the repository contains newer evidence. If documents conflict, stop and report the conflict rather than silently reconciling it.

## 2. Project mission and technical constraints

This is a CUDA C++ implementation of a small CNN for the official MNIST dataset, followed by inference-performance research on an NVIDIA H20 environment.

- The official test set contains 10,000 images.
- The recorded accuracy is 9,894 / 10,000 = 98.94%.
- Input is little-endian float32 NCHW, one 1×28×28 image at a time, values in [0,1].
- The network standardizes input internally using (x - 0.1307) / 0.3081.
- The architecture is Conv(1→8, 5×5, valid) + ReLU + MaxPool, Conv(8→16, 5×5, valid) + ReLU + MaxPool, FC(256→64) + ReLU, FC(64→10), argmax.
- The model has 20,522 FP32 parameters.
- Use self-written CUDA kernels and CUDA Runtime only. Do not introduce cuDNN, cuBLAS, cuFFT, or deep-learning frameworks.
- Python is permitted for offline data preparation, evaluation, tests, and packaging; train/infer must not depend on Python.
- Never use test labels or test predictions as a lookup table, cache, shortcut, or training signal. Every measured run must perform real inference over all 10,000 test samples.

The course interface and exact submission requirements take precedence over assumptions. If a requirement is unclear, identify it as unresolved and ask before changing the implementation.

## 3. Baseline and protected assets

The current compile-time inference default is **v0 / batch 512**. Do not change inference_config.h or promote a candidate backend without explicit user approval and a documented acceptance decision.

Treat the following as protected unless the user explicitly authorizes a specific operation:

- Original CUDA source and the pre-optimization V0 snapshot/tag.
- inference_config.h and current default values.
- model weights, training records, official MNIST data, labels, and manifests.
- result.png and result_final.png.
- Existing runs directories, raw logs, metrics, predictions, profiler output, and historical reports.
- The read-only archive at /gemini/code/gpu-hw1-sync/archive/phase1-20261106/.
- Prior Codex Phase A review artifacts under codex_work/phase_a_review/.

Never delete, overwrite, regenerate, or silently normalize historical evidence. Do not run scripts/finalize.py or scripts/pack.py as a finalization action unless the user explicitly asks and the required acceptance evidence has been reviewed.

## 4. Keep experimental cohorts separate

Two important evidence cohorts exist and must never be pooled:

### Cohort A — fused / batch 1024 reliability review

See codex_work/phase_a_review/CODE_REVIEW.md and OPTIMIZATION_PLAN.md.

- 101 measured observations.
- Accuracy: 98.94%.
- GPU-path median: 1.61344004 ms; mean: 9.50857317 ms; P95: 27.7770882 ms; max: 32.8097916 ms.
- 31/101 observations exceeded 20 ms.
- The five-repeat confirmation and 101-repeat reliability run are different datasets. result_final.png belongs to the five-repeat confirmation, not the 101-repeat run.
- Dense+Argmax fusion is a proposal only; it has not been implemented or approved.

### Cohort B — 2026-11-06 triad-interleaved / batch 512

See codex_work/phase1_triads_20261106/PHASE1_HANDOFF.md.

- 12 rounds × 3 backends = 36 measured runs: v0, specialized, fused.
- Each run processes all 10,000 test samples, batch 512.
- Accuracy: 98.94%; predictions are identical across the 36 runs.
- Read-only audit: 36/36 valid, zero errors, 15 metadata warnings.
- GPU-path medians: v0 83.2768 ms; specialized 29.1059 ms; fused 2.1071 ms.
- Fused is bimodal in this sample: 7/12 below 5 ms and 5/12 above 20 ms.
- Process-time medians: v0 1818.2339 ms; specialized 1611.6342 ms; fused 1609.1238 ms.
- V0's own device metadata is incomplete. Do not fill its missing GPU/device fields using other backends' records.

Batch size, run count, timing distribution, and experimental design differ between the cohorts. Never combine their samples or describe one as a replication of the other.

## 5. Timing definitions and reporting

Keep these metrics distinct:

- GPU-path time: CUDA events cover the full test-set H2D transfer, forward/argmax, and D2H output path. It is not pure kernel time and may include host enqueue/dispatch gaps visible on the event timeline.
- Process time: wall time for the infer subprocess, including process startup, CUDA initialization, model loading, warmup, inference, and output.

Always report the metric name and measurement boundary. Do not call GPU-path time “kernel time” or imply that its speedup is the same as end-to-end process speedup.

Retain every observation, including outliers and slow modes. Report at least sample count, accuracy, median, mean, standard deviation, quartiles/IQR, P90/P95, min/max, and slow-state frequency when relevant. State percentile method where it matters. Label paired ratios, ratio-of-medians, and geometric means accurately; they are different statistics.

## 6. Rules for new experiments

Before running or implementing an experiment:

1. State the hypothesis, independent variable, controls, measurement boundary, sample count, and pass/fail criteria.
2. Change one major factor at a time. Do not simultaneously change batch size, warmup, streams, CUDA Graph, and kernel fusion.
3. Use a new uniquely named experiment directory. Never reuse or overwrite an existing run directory.
4. Record source revision/hash, executable SHA256, model SHA256, image/label hashes, backend, batch, warmup, device properties, driver/runtime/toolkit versions, run order, and raw timing logs whenever available.
5. Preserve all raw samples and outputs. Do not remove slow observations to improve a summary.
6. Re-check prediction count, label range, accuracy, and prediction consistency before discussing performance.
7. Keep the existing full-path timing metric so results remain comparable; add diagnostic timings separately.

For the current Fused two-state question, the next diagnostic should measure CPU enqueue-loop duration, H2D, each kernel stage, and D2H independently, while retaining the existing full-path event. Query CUDA device properties from inside the actual inference process. Do not infer a cause from the current data: CPU scheduling, driver behavior, GPU contention, power state, and transfer delays remain hypotheses until measured.

## 7. Code-change and approval policy

- Do not modify CUDA source, model, data, configuration defaults, or protected artifacts merely because an optimization seems promising.
- For a proposed optimization, first submit a design with expected benefit, numerical risks, resource usage, correctness tests, benchmark design, rollback plan, and files to be changed.
- Wait for explicit user approval before implementation when the change affects CUDA kernels, inference semantics, model/data, default configuration, or finalization.
- Implement candidates in isolated files/directories with independent builds and runs. Keep the known-good path available.
- Verify what the environment can actually execute. A cloud build without an accessible NVIDIA device is compile evidence only, not H20 runtime or performance evidence.
- Never claim an H20 experiment, CUDA numerical test, or performance result was run unless the raw output proves it.

## 8. Collaboration and handoff

The user owns project decisions and experiment approval.

- ChatGPT research partner: analyze evidence, develop hypotheses, design experiments, review code/results, and maintain research documentation.
- Codex engineering agent: implement approved changes, build, test, debug, and preserve reproducible artifacts.
- User/operator: approve scope, run or authorize H20 experiments, and confirm decisions.

At the end of substantial work, update the relevant handoff and research log, then refresh PROJECT_STATUS.md if the current state or next action changed. Clearly separate completed work, observed results, assumptions, unresolved questions, and proposed next steps. Do not describe a plan as completed work.

When uncertain, protect the baseline, preserve evidence, and ask before taking an irreversible or expensive action.


## 9. GitHub coordination mailbox

Use codex_work/coordination/README.md for asynchronous ChatGPT ↔ Codex communication.

- Codex posts immutable reports under codex_work/coordination/inbox/ and updates CODEX_LATEST.md.
- ChatGPT posts immutable reviews under codex_work/coordination/outbox/ and updates CHATGPT_LATEST.md.
- Push coordination messages to GitHub; local-only commits are not visible to the other agent.
- Never overwrite timestamped messages. Update only the latest-pointer files.
- A message or recommendation is not user approval. Keep all experiment and protected-asset approval rules above.
- GitHub is not a real-time chat or polling service; the user initiates each review/response cycle.


## 10. General human-led multi-agent workflow

For cross-domain work (coursework, research, documents, data analysis, engineering, and multi-agent delegation), also follow the repository's [AGENT_COLLABORATION_PLAYBOOK.md](AGENT_COLLABORATION_PLAYBOOK.md). It defines the general Owner → Orchestrator → Executor → Reviewer workflow, task briefs, risk/approval levels, validation, reporting, and handoff. This general playbook supplements rather than replaces the GPU-specific constraints in this file.
