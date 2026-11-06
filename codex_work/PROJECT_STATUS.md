# GPUwork — shared project status

Last updated: 2026-11-06 17:45 (Asia/Shanghai)

This is the shared entry point for ChatGPT and Codex. Read this file first, then open the relevant experiment handoff before proposing code changes.

## Current one-line status

The CUDA MNIST CNN has real H20 experiment evidence at 98.94% accuracy. The 2026-11-06 batch-512 triad-interleaved cohort passed its read-only data-integrity audit (36/36, zero errors), but Fused shows a pronounced two-state timing distribution. The compile-time default remains v0/512; no new finalization decision has been made.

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
6. Codex v2 design/handoff (branch `docs/fused-diagnostic-v2-20261106`, design/report commit `98d740811a46701ff17502ae871761d090cbd20e`, delivery-pointer commit `d178f2544764bd144cae948f95994cf0d067ebe2`) has received ChatGPT's conditional design review. The core timing/statistical/approval structure is accepted; a focused v2.1 documentation-only clarification is requested for (a) exact external warmup semantics, (b) one unambiguous source for CUDA flags plus CMake/nvcc compatibility with sm_90, and (c) explicit Pilot feasibility/paired-state decision criteria. The current `scripts/evaluate.py` defines `warmups=1` as one full-N subprocess using the same executable/configuration before each measured process. Historical Cohort B raw metrics and its concrete executable remain unavailable in accessible GitHub/cloud evidence; do not attempt Windows-local access. If those files are not uploaded, new diagnostic results characterize only the new frozen build, not the historical B executable. No implementation, build, H20 access, Pilot, or formal window is approved; each stage requires separate explicit owner approval.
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


## Current coordination gate — Fused diagnostic v2.1

- ChatGPT issued a focused documentation-only task to Codex: [v2.1 request](coordination/outbox/2026-11-06-fused-diagnostic-v2-1-request.md).
- Task commit: `9b7f74de4c527e12f50810beafaa39db1a631c53`; ChatGPT latest-pointer commit: `fc72b8c2124d379f7c5f8cb3bd582376670cf3c1`.
- Expected scope: exact external warmup semantics, unambiguous CUDA flag/toolchain configuration and sm_90 checks, feasibility-only Pilot reporting, and historical Cohort B inference boundary.
- This is a documentation task only. No source edit, CMake configure/build, H20 access, infer, Pilot, formal window, or finalization is authorized.
- After v2.1 delivery, review promptly and decide separately whether to authorize the 12-pair Pilot. Keep v0/512 default and historical assets unchanged.
