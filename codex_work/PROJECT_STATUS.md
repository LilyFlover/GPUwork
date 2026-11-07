# GPUwork — shared project status

Last updated: 2026-11-07 (Asia/Shanghai)

This is the shared entry point for ChatGPT and Codex. Read this file first, then open the relevant experiment handoff before proposing code changes.

## Latest event — H20 post-build evidence package generated; Pull/review next

Owner-returned H20 terminal output on 2026-11-07 reports `ASSET_IDENTITY=PASS`, toolchain attestation created, and a build-scoped evidence ZIP:
`/gemini/code/gpu-hw1-sync/exports/h20diag-20261107-01/build-evidence-h20diag-20261107-01.zip`
- SHA256: `9219da855d82156ea0ac17d42db7bd4eddf76aecd6370d202e823e4865e63ef2`
- Inventory: 103 files; 3,333,713 uncompressed bytes.
- Test images SHA256: `bc9f8f501f39b3ca61f899a2f402edf2024bde012b73223431b6bd735e47a165`.
- Test labels SHA256: `52aa149c856ca033d02e1d2e5cc61033b4c56ed4a56f0edc328206a178c42126`.
- Model SHA256: `91d6e6b88f1c7140bcfe97ca86316d9b4920e73361b82d6712227b6ce7d22fd9`.
- Official data manifest SHA256: `ff4b4554faf294ec2a0caf25d882c693c4ef1580ae0a81576e397aa83f583214`.

These are terminal-reported values only; the ZIP has not yet been downloaded or independently verified. Next action is Windows v2 `Pull -RemoteFile <exact path>`, preserve its incoming/archive operation, and provide the pulled ZIP for independent review. No diagnostic executable or infer process has been launched; Pilot remains unreleased. The existing owner authorization still covers the 12-pair / 48-process feasibility Pilot only after the evidence gate passes.

Detailed update: [H20 post-build evidence handoff](https://github.com/LilyFlover/GPUwork/blob/d230406f954311aa65e6183d462259e8abd2a34c/codex_work/coordination/outbox/20261107-h20-postbuild-capture-and-pilot-gate.md).

## Latest gate update — Stage A passed; H20 build succeeded; post-build evidence capture is next

This dated update supersedes the earlier statement that the complete preflight transcript was unavailable. A second user-supplied preflight transcript is now available; the full independent build-evidence gate remains incomplete.

- Stage A at exact diagnostic source `657ddbceb54780c87ac49da7dedf53e5045807fc` passed: 20/20 synthetic runtime tests, eight Draft 2020-12 schemas, 107 local refs and 22 validator cases. [Immutable Stage A evidence](https://github.com/LilyFlover/GPUwork/tree/acea122f1ece61c2ce719e0df393f7138b5a87ac/codex_work/stage_a_validation_20261106_657ddbc).
- Pinned source upload operation `op-20261107t061841z-30ccda5012aa43aabb4e09223ad6cc21` reports COMPLETE, source commit `657ddbceb54780c87ac49da7dedf53e5045807fc`, profile `fused-diagnostic-v2.1`, 53 files. The source-hash output lists all 25 diagnostic files as OK.
- User-returned configure/build logs report exit 0 for both and both targets linked in fresh isolated directory `diagnostics/fused_slow_state_v2_1/build-h20diag-20261107-01`. Neither executable has been run.
- Additional preflight transcript reports Ubuntu 22.04.5 LTS / kernel 5.15.0-164-generic / x86_64; CMake 3.22.1; NVCC 12.6.85; GNU GCC 11.4.0; compute_90 and sm_90 available. `nvidia-smi` reports H20 GPU 0 and driver 610.57.04, but PCI bus ID is `[N/A]`. Host `/proc` entries must not be substituted for logical CUDA-process identity.
- NVIDIA CUDA 12.6 Update 2 Table 2 supports x86_64 GCC 6.x–13.2, so GCC 11.4.0 is within range. Table 1's x86_64 Ubuntu 22.04 row is limited to z<=4 with kernel 6.5.0-27; the observed Ubuntu 22.04.5 / 5.15.0-164 tuple is not an exact row. Section 1.2 separately lists Ubuntu 22.04.x through standard EOSS. Record this as a host OS/kernel qualification caveat, not as proven incompatibility or an exact Table 1 match. [NVIDIA CUDA 12.6.2 Linux guide](https://docs.nvidia.com/cuda/archive/12.6.2/cuda-installation-guide-linux/index.html).
- ChatGPT's [post-build capture handoff](https://github.com/LilyFlover/GPUwork/blob/d0399270bb21e73907fce58a36e4a20dbd8d0634/codex_work/coordination/outbox/20261107-h20-postbuild-capture-and-pilot-gate.md) supplies the exact next operation using the existing build, existing preflight evidence, and documented original asset paths. It also corrects an output-path trap: `capture_build_manifest.py --output` must be inside `DIAG`, not the sibling `EVIDENCE` directory.
- Remaining independent-gate items: actual uploaded `manifest.json` and `source.zip`; `toolchain-approved.json`; captured `build_manifest.json`; bound official image/label/model/manifest hashes; actual CMake/build artifacts and A/B executables for re-hashing; one scoped evidence ZIP and SHA256 inventory.
- Next: run only the read-only post-build capture/package handoff. Do not rebuild, execute binaries, run infer or start Pilot before the returned ZIP passes independent review.
- The previously owner-authorized 12-pair / 48-process Pilot remains conditionally authorized after independent build-evidence review. No duplicate owner approval will be needed if the gate passes. The frozen Pilot requires UUID and PCI identity from the actual inference process; if PCI is unavailable, fail closed and do not substitute host-level identifiers. No Window 1/2, finalization, packaging, default promotion, merge or protected asset changes.

## Current one-line status

The CUDA MNIST CNN has real H20 experiment evidence at 98.94% accuracy. The 2026-11-06 batch-512 triad-interleaved cohort passed its read-only data-integrity audit (36/36, zero errors), but Fused shows a pronounced two-state timing distribution. The compile-time default remains v0/512; no new finalization decision has been made.

## Isolated diagnostic runtime delivery — static source review accepted; execution validation pending

Codex delivered source implementation on `codex/fused-diagnostic-runtime-20261106`: immutable implementation/report/handoff commit [`530b13e487accd892051232c1d025b761dddf07a`](https://github.com/LilyFlover/GPUwork/commit/530b13e487accd892051232c1d025b761dddf07a), delivery pointer head `25d728b414cd0462a8871b481dc16e10a248857c`.

- [Runtime source / future command contract](https://github.com/LilyFlover/GPUwork/tree/530b13e487accd892051232c1d025b761dddf07a/diagnostics/fused_slow_state_v2_1).
- [Implementation report](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/coordination/inbox/20261106-1947-fused-diagnostic-runtime-implementation.md), [handoff](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/fused_diagnostics_runtime_20261106/HANDOFF_IMPLEMENTATION.md), [source audit](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/fused_diagnostics_runtime_20261106/SOURCE_EQUIVALENCE_AUDIT.md).
- At initial delivery, evidence was static-only: four byte-identical frozen snapshots, original five launch statements, fixed schedule hashes and protected-file diff. Subsequent Stage A CPU/schema validation passed, and the isolated H20 configure/build is now reported successful; no infer/runtime/numerical/performance verification has been performed.
- Static review: FDR-01 through FDR-04 are accepted at static-source-review level in the [third review](coordination/outbox/2026-11-06-fdr04-third-static-review.md). Later Stage A validation passed and the isolated H20 configure/build succeeded according to the returned transcript; complete build-evidence review and all infer/CUDA runtime validation remain pending. Default v0/512 and all historical evidence remain protected.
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



## Current coordination gate — Stage A passed; isolated H20 build logs pass; Pilot awaits complete evidence review

- FDR-01 through FDR-04 remain accepted at static-source-review level only: [third ChatGPT review](coordination/outbox/2026-11-06-fdr04-third-static-review.md).
- The owner-authorized task remains [combined validation/build and conditional H20 Pilot](coordination/outbox/20261106-2325-combined-validation-build-and-h20-pilot.md). Source remains isolated at `657ddbceb54780c87ac49da7dedf53e5045807fc`; no PR/merge.
- Stage A passed: 20/20 runtime mock tests, eight Draft 2020-12 schemas, 107 refs and 22 validator cases. The pinned upload reports 53 files and the user-returned source hash check reports all 25 diagnostic files OK.
- The user-returned H20 build transcript reports fresh isolated Release configure/build exit 0, with both A/B executables linked. This is a build result only; neither executable has been run.
- ChatGPT's current [partial build-evidence review](https://github.com/LilyFlover/GPUwork/blob/d2a757f15efb94b2642b8a2a656a3b0785789ddf/codex_work/coordination/outbox/20261107-h20-stage-b-build-evidence-review.md) does not release the Pilot gate. Required raw evidence ZIP, complete manifest, toolchain attestation, captured build manifest, asset descriptors/hashes and full preflight records are still outstanding. The current attachment is a terminal extract; actual binaries and full CMake/build artifacts have not been independently re-hashed here.
- Execution topology remains Windows-local transport/SSH to H20; cloud agents do not inherit Windows files, keys or SSH sessions. Preserve the unique build directory and all logs; do not rebuild, execute binaries, or modify source/assets to address the non-fatal A-target warning.
- Next: finish post-build capture against the existing build and actual model/images/labels/official manifest; return the scoped evidence ZIP for independent review. Only if that review passes may the previously owner-authorized 12-pair feasibility Pilot proceed.
- Pilot requires NVIDIA H20 / CC 9.0 and available CUDA UUID + PCI bus ID under the frozen policy. No Window 1/2, 101-pair run, `finalize.py`, `pack.py`, default promotion, merge, or root source/config/model/data/historical-asset changes are authorized. Default remains v0/512.
