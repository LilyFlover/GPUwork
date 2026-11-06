# GPUwork — shared project status

Last updated: 2026-11-07 (Asia/Shanghai)

This is the shared entry point for ChatGPT and Codex. Read this file first, then open the relevant experiment handoff before proposing code changes.

## Latest gate update — Stage A passed; two sync code blockers fixed, Windows/H20 pending

This dated update supersedes older CPU-validation-pending/upload-blocked descriptions below; historical evidence and earlier decisions remain preserved.

- Stage A at exact diagnostic source `657ddbceb54780c87ac49da7dedf53e5045807fc` already passed: 20/20 synthetic runtime tests, eight Draft 2020-12 schemas, 107 local refs and 22 validator cases. [Immutable Stage A evidence](https://github.com/LilyFlover/GPUwork/tree/acea122f1ece61c2ce719e0df393f7138b5a87ac/codex_work/stage_a_validation_20261106_657ddbc).
- Owner then explicitly requested fixing the two upload gates. On existing `chore/add-gpu-sync-tool`, implementation `026e1e01ac8ddc2c3fbeffc5e0965934084304e7` adds explicit SourceCommit and the exact 25-file diagnostic profile plus original review inventory. Pinned mode fetches refs without merge/checkout/reset; manifest.commit remains the packaged source SHA while checkout/upstream SHAs are separately audited.
- Actual cloud validation: full Python3.12.14/Linux tests and full GBK-default I/O emulation each 55 total / 51 pass / 4 PowerShell skips. Two real GitHub CPU-only Prepare operations each packaged 53 files from 657ddbc, all payloads equal Git blobs, including all 25 runtime files and the original review inventory. Source checkout remained clean at a34ef80. [Report/evidence](https://github.com/LilyFlover/GPUwork/blob/933e4abce63fe5d08afbccae2de56adfb9880a8d/codex_work/coordination/inbox/20261107-0027-sync-fixed-source-gates.md).
- Tool feature HEAD `e0d0d679578b39f87cd49469cd57361cc8c9fe95`; report/evidence/handoff commit `933e4abce63fe5d08afbccae2de56adfb9880a8d`. No tool/runtime source merged into main; this update changes documentation only.
- Windows native Python3.11/PowerShell/OpenSSH, actual Push/Pull, H20 preflight/build/Pilot remain unverified/not executed. [New Windows handoff](https://github.com/LilyFlover/GPUwork/blob/933e4abce63fe5d08afbccae2de56adfb9880a8d/tools/windows-sync/PINNED_DIAGNOSTIC_HANDOFF.md) replaces only the old blocked sync gate/examples; it independently deploys exact tool files without switching the diagnostic repo or overwriting the old root script.
- Next: user-local test/Prepare/Push → Windows-launched `ssh gemini` → isolated H20 Stage B → return actual build evidence → independent ChatGPT review → existing conditionally authorized 12-pair Pilot only. No formal windows, finalization, default promotion, protected asset edits or new GPU performance claims.

## Current one-line status

The CUDA MNIST CNN has real H20 experiment evidence at 98.94% accuracy. The 2026-11-06 batch-512 triad-interleaved cohort passed its read-only data-integrity audit (36/36, zero errors), but Fused shows a pronounced two-state timing distribution. The compile-time default remains v0/512; no new finalization decision has been made.

## Isolated diagnostic runtime delivery — static source review accepted; execution validation pending

Codex delivered source implementation on `codex/fused-diagnostic-runtime-20261106`: immutable implementation/report/handoff commit [`530b13e487accd892051232c1d025b761dddf07a`](https://github.com/LilyFlover/GPUwork/commit/530b13e487accd892051232c1d025b761dddf07a), delivery pointer head `25d728b414cd0462a8871b481dc16e10a248857c`.

- [Runtime source / future command contract](https://github.com/LilyFlover/GPUwork/tree/530b13e487accd892051232c1d025b761dddf07a/diagnostics/fused_slow_state_v2_1).
- [Implementation report](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/coordination/inbox/20261106-1947-fused-diagnostic-runtime-implementation.md), [handoff](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/fused_diagnostics_runtime_20261106/HANDOFF_IMPLEMENTATION.md), [source audit](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/fused_diagnostics_runtime_20261106/SOURCE_EQUIVALENCE_AUDIT.md).
- Static file evidence only: four byte-identical frozen snapshots, original five launch statements, fixed schedule hashes and protected-file diff. No syntax, build, CPU test, CUDA/runtime/numerical/performance verification performed or claimed.
- Static review: FDR-01 through FDR-04 are now accepted at static-source-review level in the [third review](coordination/outbox/2026-11-06-fdr04-third-static-review.md). No Python tests, syntax/import checks, Schema validation, build or runtime validation have been executed. Next gate: explicit owner decision on CPU-only mock tests, syntax/import checks and Schema validation. Configure/generate, toolchain/compiler preflight, build/link, infer/CUDA, Windows/H20/SSH access, Pilot/windows and finalization remain separately unauthorized. Default v0/512 and all historical evidence remain protected.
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
6. Codex v2.1 design remains the accepted basis for a future bounded 12-pair feasibility Pilot. The owner approved isolated diagnostic-runtime implementation only; Codex delivered it on codex/fused-diagnostic-runtime-20261106 (implementation commit 530b13e487accd892051232c1d025b761dddf07a). Static review cycles subsequently accepted FDR-01 through FDR-04, with the third review recorded at coordination/outbox/2026-11-06-fdr04-third-static-review.md. This is source-review acceptance only: no Python tests/syntax/import checks, Schema validation, configure/build, infer, H20 access or Pilot has been performed or authorized. Root inference sources/config/default, model/data and historical assets remain protected.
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


## Current coordination gate — combined validation/build authorized; H20 Pilot conditionally authorized through Windows-local SSH

- FDR-01 through FDR-04 are accepted at static-source-review level only: [third ChatGPT review](coordination/outbox/2026-11-06-fdr04-third-static-review.md).
- Owner explicitly authorized CPU validation and CUDA toolchain/build together, followed by a bounded actual H20 Pilot after independent build-evidence review.
- Corrected task: [combined validation + build + conditional H20 Pilot](coordination/outbox/20261106-2325-combined-validation-build-and-h20-pilot.md), latest task-file update commit `114cc148d4799edfaa850cf6bfd23b232473a2e2`.
- Code source remains isolated on `codex/fused-diagnostic-runtime-20261106`, immutable source commit `657ddbceb54780c87ac49da7dedf53e5045807fc`; no PR/merge.
- **Execution topology:** Codex cloud has GitHub/cloud checkout access only; it does not inherit the user's Windows filesystem, PowerShell, SSH config/private key or `gemini` alias. The established transport is Windows-local `E:\\0_Venus\\GPU-H20-Sync\\gpu-sync.ps1`: Codex → GitHub → Windows `Prepare/Push` → SCP/SSH alias `gemini` → H20 staging directory. The tool transports and archives; it does not execute arbitrary remote build/run commands.
- Codex runs CPU-only validation and prepares exact H20 commands/evidence checklist. The user runs toolchain preflight/build/Pilot from the Windows-launched `ssh gemini` session, then retrieves a scoped evidence ZIP using `-Action Pull`. ChatGPT independently reviews returned evidence.
- Before sync, the user's local clone must be verified to track the intended diagnostic branch and exact commit; the sync tool follows its current tracking branch and does not guess/switch/merge. Confirm the generated ZIP manifest includes required diagnostic paths. No automatic branch changes.
- Sequence: CPU syntax/import/mock/schema validation → user-run H20 toolchain preflight and isolated Release build → independent ChatGPT review of actual build evidence → user-run 12-pair H20 Pilot only (48 processes).
- Pilot requires H20 / CC 9.0 and available CUDA UUID + PCI bus ID. The 10% paired-difference threshold is descriptive only. Pilot authorization is conditional on the prior gates; no duplicate owner approval is needed if they pass.
- No Window1/Window2, 101-pair run, `finalize.py`, `pack.py`, default promotion, merge, or root source/config/model/data/historical-asset changes are authorized. Default remains v0/512; preserve all historical evidence.
