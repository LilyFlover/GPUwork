# GPUwork — shared project status

Last updated: 2026-11-07 (Asia/Shanghai)

This is the shared entry point for ChatGPT and Codex. Read this file first, then open the relevant experiment handoff before proposing code changes.

## Latest event — NSYS investigation paused; environment hypotheses archived; root cause unresolved

Date: 2026-11-07 (Asia/Shanghai). Detailed record: [H20 NSYS investigation closeout](coordination/outbox/20261107-h20-nsys-investigation-closeout.md).

- Owner chose to stop further NSYS troubleshooting for now. The investigation is paused/closed as a workstream, **not** as a root-cause resolution.
- NSYS 2024.3.2.0 binary SHA256: `6f6aaffb2742ff33587f403cbcd8d418009657f21a817fc9e80e0daae849aeff`. Historical attempts fail before the target at `CudaGpuInfoDumper::GetGpuInfoList` / Boost `input stream error`, even with CPU sampling/context-switch and tracing disabled.
- Final owner transcript shows three preload-like shared objects in `ldd` output for both NSYS and nvidia-smi although `LD_PRELOAD` is unset and they are absent from NSYS `DT_NEEDED`: Orion `libnccl_preload.so`, Orion `preloadrun.so`, and Libra `preloadrun.so`. A global `/etc/ld.so.preload` or runtime injection is a plausible lead, not a proven cause.
- Other unproven hypotheses: container GPU visibility/namespace mapping (eight host procfs H20 entries vs one NVML-visible H20; previously documented), multiple user-space driver library versions / loader selection, NSYS 2024.3.2.0 internal GPU enumeration or driver interoperability, and container capabilities/security policy. CPU perf restrictions are confirmed but do not explain the GPU-info failure.
- No further profiler attempts, environment changes, installs, permission/driver changes or diagnostics are authorized/planned in this paused workstream.
- The completed Pilot remains valid for feasibility: 12/12 pairs, 48/48 valid processes, 98.94% accuracy. Slow-state root cause remains unknown; event intervals do not prove active kernel duration. Default remains v0 / batch 512. No finalization, packaging, formal window, merge or promotion.

## Historical event — H20 build evidence passed; Pilot released (superseded by completed Pilot review)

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

The isolated H20 Pilot is complete (12/12 pairs, 48/48 valid processes, 98.94%) and batch-localized slow-state intervals; root cause remains unknown. NSYS troubleshooting is paused. No immediate engineering action is active. Course final acceptance is not confirmed: on current GitHub main, evaluation.json and REPORT.md exist, but root result.png/result_final.png, runs/final/acceptance.json and the final submission ZIP were not found; these may exist outside GitHub and were not checked. Default remains v0/512.

## Isolated diagnostic runtime — H20 feasibility Pilot completed; performance diagnosis paused

Codex delivered the isolated source implementation on `codex/fused-diagnostic-runtime-20261106`; the source, handoff and audit remain immutable at [implementation commit](https://github.com/LilyFlover/GPUwork/commit/530b13e487accd892051232c1d025b761dddf07a).

- [Runtime source / command contract](https://github.com/LilyFlover/GPUwork/tree/530b13e487accd892051232c1d025b761dddf07a/diagnostics/fused_slow_state_v2_1).
- [Implementation report](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/coordination/inbox/20261106-1947-fused-diagnostic-runtime-implementation.md), [handoff](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/fused_diagnostics_runtime_20261106/HANDOFF_IMPLEMENTATION.md), [source audit](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/fused_diagnostics_runtime_20261106/SOURCE_EQUIVALENCE_AUDIT.md).
- Stage A CPU/schema validation passed; independent H20 build-evidence review passed with qualifications; the isolated H20 Pilot subsequently completed with 12/12 pairs and 48/48 valid inference processes. See the dated build/Pilot reviews and archived evidence.
- The Pilot establishes feasibility and batch-level localization, not the active-kernel-versus-stream-gap root cause. NSYS troubleshooting has now been paused by owner decision; no further profiler/environment work is planned unless explicitly reopened.
- No diagnostic CUDA code was merged into main. Main-branch updates here are coordination/status/report documents only; historical source, builds, models, data and evidence remain protected.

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

1. Pilot correctness and record integrity passed within this new diagnostic cohort: 48/48 valid, one prediction hash, 98.94% accuracy, stable H20 identity.
2. Both A and B show fast/slow states. A: 9/12 fast, 3/12 slow. B: 3/12 fast, 9/12 slow. Do not interpret the A/B difference as a clean causal instrumentation effect.
3. All nine slow B runs have one extreme Conv1 same-stream event interval at a varying batch index; Pair 05 also has a large FC1 interval. Typical individual Conv1 batch intervals remain around 0.022–0.026 ms.
4. CUDA event stage intervals are not pure kernel active durations. The observations are consistent with a localized delay in the stream timeline, but GPU preemption, other-context interference, clocks/power, driver behavior and kernel execution effects remain unproven hypotheses.
5. The historical 2026-11-06 Cohort B binary is still not established as identical to this diagnostic build; this Pilot characterizes only the new frozen build.
6. GPU-path time includes H2D + forward/argmax + D2H and is not pure kernel time or process wall time.
7. No result justifies changing the default or claiming a stable end-to-end speedup.

## Next actions — project temporarily paused

1. No immediate engineering or profiling action is required. NSYS troubleshooting is paused; do not continue its environment investigation unless the owner explicitly reopens it.
2. Keep Cohorts A and B, the completed Pilot, all historical archives, model/data, images and default v0/512 immutable.
3. If the course assignment has already been submitted and accepted, the project may be closed without reopening performance diagnosis.
4. If the course assignment has not yet been submitted, create a separately scoped final H20 acceptance/submission task using `FINAL_VALIDATION.md` and `COURSE_REQUIREMENTS.md`. Current GitHub main does not contain the final result image or final submission archive; local/H20 copies have not been checked.
5. Performance Window 1/2, the 101-pair runs, alternate timeline capture, Dense+Argmax, CUDA Graph and double-buffer work are optional future research, all on hold. Any resumption requires a fresh design review and owner authorization.
6. Do not run `finalize.py` or `pack.py`, change `inference_config.h`, model, data, protected root CUDA source, or v0/512 default without a separate explicit decision/authorization.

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





## Project pause/readiness review

- Current assessment: **temporarily paused — engineering baseline preserved; Pilot complete; performance root cause unresolved; course submission closeout to be confirmed**.
- Detailed review: [GPUwork project pause / readiness review](coordination/outbox/20261107-gpu-project-pause-readiness-review.md).

## Current coordination gate — project paused; course closeout confirmation pending

- Build evidence review and the bound Pilot approval are retained in [build-evidence review](coordination/outbox/20261107-h20-build-evidence-review.md) and [phase approval artifact](fused_diagnostics_runtime_20261106/phase_approvals/pilot-h20diag-20261107-01-r01.json).
- Pilot output archive: Pull operation `op-20261107t132730z-4952ccbe250a4c0cbe175ec8d518f4fa`, ZIP SHA256 `45b719874e4df07e0f589f622a2bdd9293cd82f974f5b5e4ce1962e7b72e6b37`; owner-returned ZIP CRC and internal SHA256 checks passed.
- Pilot complete: 12/12 pairs, 48/48 valid processes, 0 incomplete pairs, one prediction hash, 98.94% accuracy, and H20/CC9.0/UUID/PCI identity available in every infer-process record.
- [Batch-level independent review](coordination/outbox/20261107-h20-pilot-batch-level-review.md): all 9 slow B runs have an extreme Conv1 stage interval; Pair 05 also has a large FC1 interval. Event intervals do not prove active kernel duration or root cause.
- NSYS investigation closeout: [final review](coordination/outbox/20261107-h20-nsys-investigation-closeout.md). NSYS work is paused; no more profiler/environment diagnostics are planned unless explicitly reopened.
- Course final-submission artifacts checked on GitHub main: `evaluation.json` and `REPORT.md` present; root `result.png`, `result_final.png`, `runs/final/acceptance.json`, and final ZIP not found. Windows/H20 copies are not accessible/verified by this check.
- The project can remain paused. If already submitted and accepted externally, mark course closeout complete. Otherwise, only the final H20 acceptance and submission package remain as a concrete course-delivery task.
- No Window 1/2, 101-pair run, alternate timeline capture, `finalize.py`, `pack.py`, default promotion, merge, or protected root/model/data/history changes.
- Default remains v0/512.


## Separate workstream — GPU course offline exam assistant (2026-12-05)

This workstream is separate from the H20 MNIST inference optimization research above. It is exam preparation, not a CUDA kernel implementation task.

- Taskbook: course_exam_2026/TASKBOOK.md.
- Progress: course_exam_2026/PROGRESS.md.
- Current deployment: user has installed LM Studio Bionic. Its Runtime screen shows zero installed engines; CUDA llama.cpp Windows v2.86.0 (632.06 MB) is offered. Explore reports Network connection failed / Hugging Face search failed.
- User confirms Chrome can open Hugging Face and LM Studio; current evidence does not support a claim that Hong Kong IP is region-blocked.
- User selected Qwen3.5-4B Q4_K_M as the first model to deploy. Exact pinned GGUF: revision e52a809eba94f740f51bdd80a73f189d06ac9347, 2.71GB, SHA256 25082a7dd3776cc3c741c6347d3bd04523f05796607b3fbc32fa3a25dfa1418c.
- Next: download the pinned GGUF in browser, verify hash, inspect Bionic Local Models → Library, then install CUDA llama.cpp Runtime separately. No model download, import, runtime installation, or inference is yet confirmed.
- Cross-vendor model comparison remains open after first deployment; Qwen is not preselected as final winner.

### Offline GPU exam preparation — public resource search update (2026-12-05)

- First public search found no verifiable complete historical UCAS GPU Architecture & Programming final exam paper or official answer key.
- Confirmed direct teacher exam hint: NutShellGPUbackend GuidanceHW2Basic.md §4.1 explicitly links RTL_NUM_LANES=4 with a final-exam 4-lane hand calculation; this confirms the topic, not the full original question.
- Located 2025-fall student project GPU-Tutor with 8,140 processed Q&A records and self-built evaluation sets; these are STUDENT_PROJECT candidates, not teacher originals. 695 Doubao-generated Q&A entries are duplicated in a chapter-wise partition and aggregate file.
- Detailed review: [PUBLIC_EXAM_RESOURCE_REVIEW.md](course_exam_2026/PUBLIC_EXAM_RESOURCE_REVIEW.md). Current progress: [PROGRESS.md](course_exam_2026/PROGRESS.md).
