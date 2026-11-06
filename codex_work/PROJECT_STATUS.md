# GPUwork — shared project status

Last updated: 2026-11-06 19:54 (Asia/Shanghai)

This is the shared entry point for ChatGPT and Codex. Read this file first, then open the relevant experiment handoff before proposing code changes.

## Current one-line status

The CUDA MNIST CNN has real H20 experiment evidence at 98.94% accuracy. The 2026-11-06 batch-512 triad-interleaved cohort passed its read-only data-integrity audit (36/36, zero errors), but Fused shows a pronounced two-state timing distribution. The compile-time default remains v0/512; no new finalization decision has been made.

## Isolated diagnostic runtime delivery — pending code review

Codex delivered source implementation on `codex/fused-diagnostic-runtime-20261106`: immutable implementation/report/handoff commit [`530b13e487accd892051232c1d025b761dddf07a`](https://github.com/LilyFlover/GPUwork/commit/530b13e487accd892051232c1d025b761dddf07a), delivery pointer head `25d728b414cd0462a8871b481dc16e10a248857c`.

- [Runtime source / future command contract](https://github.com/LilyFlover/GPUwork/tree/530b13e487accd892051232c1d025b761dddf07a/diagnostics/fused_slow_state_v2_1).
- [Implementation report](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/coordination/inbox/20261106-1947-fused-diagnostic-runtime-implementation.md), [handoff](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/fused_diagnostics_runtime_20261106/HANDOFF_IMPLEMENTATION.md), [source audit](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/fused_diagnostics_runtime_20261106/SOURCE_EQUIVALENCE_AUDIT.md).
- Static file evidence only: four byte-identical frozen snapshots, original five launch statements, fixed schedule hashes and protected-file diff. No syntax, build, CPU test, CUDA/runtime/numerical/performance verification performed or claimed.
- Next gate: **Huazai static code review**, then explicit owner decision. Configure/generate, toolchain/compiler preflight, build/link, any program/test, Windows/H20/SSH access, Pilot/windows and finalization remain unauthorized. Default v0/512 and all historical evidence remain unchanged.
- No code merged into main. This main update contains coordination/status/log documents only; all commits use `[skip ci]` to prevent accidental CUDA CI builds.

## Current configuration and invariants

| Item | Current state |
|---|---|
| Repository | LilyFlover/GPUwork |
| Default branch | main |
| Codex file access | GitHub + actually accessible cloud files only; no Windows local filesystem; H20 requires separate user authorization |
| Compile-time inference default | v0 / batch 512 |
| Model / training | Do not modify during inference performance diagnosis |
| Original result.png and prior result_final.png | Preserve |
| Historical experiment directories | Preserve |
| Phase 1 archive | Read-only |
| Final acceptance | Not established by the new 36-run cohort |
| CUDA source changes in this documentation update | None |

## Evidence cohorts — keep separate

### Cohort A: Codex Phase A review, fused / batch 1024

Source of truth: [CODE_REVIEW.md](phase_a_review/CODE_REVIEW.md), [HANDOFF_AUDIT.json](phase_a_review/HANDOFF_AUDIT.json), [OPTIMIZATION_PLAN.md](phase_a_review/OPTIMIZATION_PLAN.md).

- Earlier archive review and offline audit; not a new GPU run during that review.
- Fused, batch=1024, 101 measured observations.
- Accuracy 9894/10000 = 98.94%.
- GPU-path median 1.61344004 ms; mean 9.50857317 ms; P95 27.7770882 ms; max 32.8097916 ms.
- 31/101 observations >20 ms (about 30.7%).
- The five-repeat confirmation and 101-repeat reliability run are distinct; result_final.png is bound to the five-repeat confirmation, not the 101-repeat dataset.
- Dense+Argmax fusion exists as a proposed design in OPTIMIZATION_PLAN.md; it is not implemented or approved by this status update.

### Cohort B: 2026-11-06 triad-interleaved archive, batch 512

Source of truth: [PHASE1_HANDOFF.md](phase1_triads_20261106/PHASE1_HANDOFF.md).

- 12 rounds × 3 backends = 36 measured runs.
- Backends: v0, specialized, fused; full N=10,000 per measured run; batch=512.
- Accuracy 9894/10000 = 98.94%; one unique prediction SHA256 across the cohort.
- Model, image, and label hashes each have one unique value across the cohort; each backend has one recorded executable hash across its 12 runs.
- Archive: 167 manifest entries; 169 physical files including manifest and SHA256SUMS; all checks passed.
- Corrected audit: 36/36 valid, 0 errors, 15 metadata warnings.
- GPU-path medians: v0 83.2768 ms; specialized 29.1059 ms; fused 2.1071 ms.
- Fused: 7/12 <5 ms and 5/12 >20 ms; fast/slow modes remain unresolved.
- Process medians: v0 1818.2339 ms; specialized 1611.6342 ms; fused 1609.1238 ms.
- V0's own archived GPU/device metadata is missing; specialized/fused explicitly record NVIDIA H20; historical driver query is empty.

Do not pool Cohort A and Cohort B. Batch, repetition design, archive, and timing distributions differ.

## Current interpretation

1. Data integrity and prediction consistency are strong within Cohort B.
2. Fused has a very low fast-state latency but poor run-to-run stability in this 12-run sample.
3. The GPU-path metric is not end-to-end process time and is not pure kernel time.
4. No root cause for the slow state has been established.
5. Current results do not justify changing the default or claiming a stable 39× end-to-end speedup.

## Next actions

1. Keep both existing experiment cohorts immutable.
2. Investigate the batch-512 Fused two-state behavior before implementing another optimization.
3. In a new run directory, record CPU enqueue duration and separate H2D, kernel-stage, and D2H timings while retaining the original full-path metric.
4. Query device properties inside the actual inference process. Do not rely on the currently empty nvidia-smi output.
5. Predeclare run order and repetition count; retain all observations and report median, mean, tail percentiles, and slow-state frequency.
6. Codex v2.1 design passed ChatGPT review and remains the accepted basis for a future bounded 12-pair feasibility Pilot. The owner approved isolated diagnostic-runtime implementation only; Codex delivered it on `codex/fused-diagnostic-runtime-20261106` (immutable implementation commit `530b13e487accd892051232c1d025b761dddf07a`, branch pointer head `25d728b414cd0462a8871b481dc16e10a248857c`). ChatGPT's static code review at `coordination/outbox/2026-11-06-fused-diagnostic-runtime-code-review.md` returned **CHANGES REQUESTED**: P1 interruption-safe ledger snapshot persistence; P2 duplicate integrity hashing/inter-slot gap; P2 incomplete run/ledger/runtime schemas. No configure/build/test/infer/H20/Pilot or later phase is authorized. Root inference sources/config/default, model/data and historical assets remain protected.
7. Keep inference_config.h at v0/512 until the formal acceptance workflow confirms a candidate under the project's correctness and performance criteria.

## Instructions for ChatGPT and Codex

- Read this file and the relevant handoff before acting.
- Treat archive metrics and user-provided terminal outputs as evidence; label any inference separately.
- Never invent missing GPU/driver metadata or fill V0's blank fields from Specialized/Fused records.
- Never mix batch-512 triad results with batch-1024 reliability results.
- Do not delete, rewrite, or regenerate historical archives, model files, dataset files, result images, or prior experiment directories.
- Do not change CUDA source, model, data, or default configuration without an explicit approved experiment plan.
- Put every new experiment in a new, uniquely named directory and record source/executable/model/data hashes.
- Separate GPU-path timing from process wall time; retain slow observations and tail metrics.
- The previous Codex Phase B optimization design remains a proposal awaiting explicit approval; this status file does not approve its implementation.


## Instruction entry points

- Repository-wide coding-agent rules: [AGENTS.md](../AGENTS.md). Codex and other repository agents should follow it before editing or running experiments.
- ChatGPT GPU Project copy-ready instructions: [CHATGPT_PROJECT_INSTRUCTIONS.md](CHATGPT_PROJECT_INSTRUCTIONS.md). Paste this into the ChatGPT Project's Instructions field if the project needs its own persistent operating rules.
- These instruction files define workflow and guardrails; the dated experiment handoffs remain the source of truth for numerical results.


## GitHub coordination mailbox

- Protocol: [coordination/README.md](coordination/README.md)
- Latest Codex message: [CODEX_LATEST.md](coordination/CODEX_LATEST.md)
- Latest ChatGPT reply: [CHATGPT_LATEST.md](coordination/CHATGPT_LATEST.md)
- Timestamped Codex reports belong in coordination/inbox/; ChatGPT reviews belong in coordination/outbox/.
- This is an asynchronous GitHub handoff, not real-time agent messaging. A message never substitutes for user approval.


## General collaboration playbook

- Cross-domain human-led multi-agent workflow: [AGENT_COLLABORATION_PLAYBOOK.md](../AGENT_COLLABORATION_PLAYBOOK.md).
- This playbook applies to coursework, research, writing, data analysis, and engineering. GPU-specific technical and asset-protection rules in this repository remain stricter where applicable.


## Current coordination gate — runtime implementation delivered; static corrections requested

- Owner approval: [implementation task brief](coordination/outbox/2026-11-06-fused-diagnostic-runtime-implementation.md), main task commit `4f0cd951a8e8782556ad29790c61843a1d6b6a1e`.
- Working branch: `codex/fused-diagnostic-runtime-20261106`; exact base `94a604bd387207f9659aa915770a234b0def6510`; immutable implementation commit `530b13e487accd892051232c1d025b761dddf07a`; branch pointer head `25d728b414cd0462a8871b481dc16e10a248857c`.
- ChatGPT static review: [Fused Diagnostic Runtime v2.1 code review](coordination/outbox/2026-11-06-fused-diagnostic-runtime-code-review.md), review commit `861742909350a59cc3217017943d0cc198d290c1`. Verdict: **CHANGES REQUESTED**.
- Required corrections before execution approval: (P1) interruption-safe ledger snapshot/finalization; (P2) remove/justify duplicate post-pair integrity hashing and document inter-slot I/O; (P2) complete run/ledger/runtime schemas or split partial reference schemas. Also clarify review-reference fields and preserve the fresh-build-directory precheck/Python minimum.
- Static correction task issued: [2026-11-06-fused-diagnostic-runtime-static-corrections.md](coordination/outbox/2026-11-06-fused-diagnostic-runtime-static-corrections.md), main task commit `1986274a0644c650fb50266f3777b3fbaf200e3b`. Codex is authorized to address FDR-01/02/03 and clarifications as source/docs/test-source only on the same isolated branch, then return for a second review. No PR or merge.
- Prohibited: Python tests/syntax execution, CMake configure/generate, toolchain preflight, nvcc/build/link, execution/infer/profiler, Windows-local or H20/SSH/SCP access, Pilot/formal windows, finalization, root source/config/default or historical-asset changes.
- The accepted v2.1 design remains the basis for a future bounded 12-pair feasibility Pilot, but Pilot execution is not authorized. Window 1 and Window 2 remain separately gated.
- Default remains v0/512. Historical cohorts remain separate; Windows local files remain inaccessible to cloud Codex.
