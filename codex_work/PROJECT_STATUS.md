# GPUwork — shared project status

Last updated: 2026-11-07 (Asia/Shanghai)

This is the shared entry point for ChatGPT and Codex. Read this file first, then open the relevant experiment handoff before proposing code changes.

## Latest event — H20 build evidence independently passed; 12-pair Pilot is released, run pending

ChatGPT independently reviewed the owner-uploaded `result.zip` (Pull operation `op-20261107t120608z-d4617b24cc85482887f3d5017d002b87`):
- ZIP SHA256 `9219da855d82156ea0ac17d42db7bd4eddf76aecd6370d202e823e4865e63ef2`; 103 files; 3,333,713 uncompressed bytes; ZIP integrity passed; all 102 SHA256SUMS entries passed.
- Nested source bundle: 53/53 manifest entries match; reviewed source list 25/25; build-manifest source descriptors 19/19; build manifest schema 0 errors.
- Configure/build/capture exit codes are all 0; A/B executables and their hashes match the build manifest. A is `GPU_STAGE_EVENTS=0`; B is `GPU_STAGE_EVENTS=1`; both compile for sm_90.
- Images, labels and model hashes match the previously audited Phase A values. The H20 capture reports `ASSET_IDENTITY=PASS`; raw asset files are not included in the evidence ZIP.
- Qualifications: Ubuntu 22.04.5/kernel 5.15.0-164 is not an exact Table 1 tuple in the cited CUDA 12.6.2 guide (GCC 11.4 is within its stated range); `nvidia-smi` reports PCI bus ID `[N/A]`; actual CUDA-process UUID and PCI identity remain mandatory. One non-fatal A-build warning reports unused `stage_sum`.

**Decision: BUILD EVIDENCE PASS WITH QUALIFICATIONS.** The existing owner authorization now releases only the 12-pair / 48-process feasibility Pilot. Neither executable has yet been run. The Pilot approval is bound to build-manifest SHA256 `e5f19be954a8b6bf055cf37bf037b86fb12a26daeb39c4f04a76757010c0b05f` and schedule SHA256 `83870828e02291378bae1d5f204347cc21c9d741070ab8e0ff8de905b5608316`. It requires actual infer-process UUID and PCI identity (`require_available`); if either is unavailable, stop and preserve incomplete evidence.

- [Independent build-evidence review](https://github.com/LilyFlover/GPUwork/blob/5c3dba950d44f8340f425b0a4c29e4bf6cb2618c/codex_work/coordination/outbox/20261107-h20-build-evidence-review.md)
- [Phase-specific Pilot approval JSON](https://github.com/LilyFlover/GPUwork/blob/78bc00cb02049adf5e8ac62b0499fc2e801995d1/codex_work/fused_diagnostics_runtime_20261106/phase_approvals/pilot-h20diag-20261107-01-r01.json) (SHA256 `06ba2b9893f535c9a4a5d9555bfc62d4e83c70276183c1dbb14fda9fc462b967`)
- [Post-build capture handoff](https://github.com/LilyFlover/GPUwork/blob/d230406f954311aa65e6183d462259e8abd2a34c/codex_work/coordination/outbox/20261107-h20-postbuild-capture-and-pilot-gate.md)

Next: create this exact approval file in the isolated H20 diagnostic directory and execute only the single `pilot` phase. No Window 1/2, 101-pair run, `finalize.py`, `pack.py`, merge, or default promotion.

## Historical gate update — pre-Pull state (superseded by latest event)

This section is retained for chronology. Its then-pending evidence-capture/Pull steps were completed and superseded by the independent build-evidence review recorded above.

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

1. Keep Cohorts A and B, all historical archives, model/data, images and default v0/512 immutable.
2. Run only the already authorized 12-pair feasibility Pilot against build `h20diag-20261107-01`, using the exact phase approval linked above.
3. Require actual infer-process device name NVIDIA H20, compute capability 9.0, and available CUDA UUID plus PCI bus ID. If either optional identity is unavailable, stop; do not substitute host-level `/proc` metadata or relax the policy.
4. Review every raw stdout/stderr, ledger, prediction hash, accuracy, stage timing, paired state table and persistence artifact. Retain all slow observations and any incomplete pair.
5. Pilot findings characterize only this new frozen diagnostic build; the historical Cohort B executable remains unrecovered, so do not claim historical root-cause attribution.
6. Window 1 (101 pairs) requires a separate review and owner authorization after Pilot review. Window 2 likewise requires a separate review/authorization after Window 1.
7. Do not run `finalize.py` or `pack.py`; do not change `inference_config.h`, model, data, CUDA source in the protected root, or the v0/512 default.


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



## Current coordination gate — build evidence passed; 12-pair Pilot authorized, execution pending

- FDR-01 through FDR-04 remain accepted at static-source-review level only: [third ChatGPT review](coordination/outbox/2026-11-06-fdr04-third-static-review.md).
- Stage A passed: 20/20 runtime mock tests, eight Draft 2020-12 schemas, 107 refs and 22 validator cases.
- Isolated H20 Release configure/build passed; both A/B executables linked. The independently checked 103-file evidence ZIP passed all internal checks; see [build-evidence review](coordination/outbox/20261107-h20-build-evidence-review.md).
- Phase approval is bound to build-manifest SHA `e5f19be954a8b6bf055cf37bf037b86fb12a26daeb39c4f04a76757010c0b05f`, Pilot schedule SHA `83870828e02291378bae1d5f204347cc21c9d741070ab8e0ff8de905b5608316`, and run ID `pilot-h20diag-20261107-01-r01`.
- Next operation: create the bound approval file in the isolated H20 diagnostic directory and run only the Pilot. This is the first infer/CUDA execution in this diagnostic task; no binary has yet been launched.
- Runtime device gate remains strict: actual process must report NVIDIA H20 / CC 9.0 and both UUID and PCI bus ID available. If not, stop and preserve failure evidence; no host-level identity substitution or silent policy relaxation.
- The Pilot is feasibility-only. No Window 1/2, 101-pair run, `finalize.py`, `pack.py`, default promotion, merge, or protected root/model/data/history changes.
- Default remains v0/512.

