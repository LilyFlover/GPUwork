# GPUwork research log

This log records dated findings and decisions. Each entry links to the detailed handoff for its experiment cohort.

## 2026-11-06 — batch-512 triad-interleaved benchmark and archive audit

Detailed record: [PHASE1_HANDOFF.md](phase1_triads_20261106/PHASE1_HANDOFF.md).

### Experiment

- 12 rounds, each containing v0, specialized, and fused.
- 36 measured runs total; full official test set N=10,000; batch=512.
- Archive: /gemini/code/gpu-hw1-sync/archive/phase1-20261106/
- Archive is read-only; manifest and SHA256 checks passed.

### Integrity result

- 36/36 runs parsed; zero audit errors; 15 metadata warnings.
- Model, images, labels, and predictions each have one unique recorded SHA256 across the cohort.
- Each backend has one recorded executable hash across its 12 runs.
- All three backends produced identical predictions and 98.94% accuracy in the archived metrics.
- V0 logs omit device_name and warmup_samples; V0 GPU metadata and all historical driver-query fields are blank. Do not infer missing values.

### Performance observation

GPU-path median (ms): v0 83.2768; specialized 29.1059; fused 2.1071.

Fused has two observed states: 7/12 measurements below 5 ms (mean 2.0049 ms), 5/12 above 20 ms (mean 27.7694 ms). No observation lies between 5 and 20 ms. This is a descriptive bimodal pattern; cause is unknown.

Process-time medians (ms): v0 1818.2339; specialized 1611.6342; fused 1609.1238. GPU-path speedup must not be described as the same end-to-end speedup.

### Decision

No source, model, data, image, archive, or default configuration changes. Do not run finalize.py yet. Next: diagnose CPU enqueue, H2D, individual kernels, D2H, and device properties in a new experiment directory; retain all slow observations.

## Earlier work

The separate batch-1024 / 101-repeat fused reliability audit is documented in [phase_a_review/CODE_REVIEW.md](phase_a_review/CODE_REVIEW.md). Its statistics must not be pooled with the batch-512 triad cohort. The corresponding [OPTIMIZATION_PLAN.md](phase_a_review/OPTIMIZATION_PLAN.md) is a proposal awaiting user approval, not an implemented change.


## 2026-11-06 — ChatGPT review of Codex Fused diagnostic v1 (design review only)

- Review: [ChatGPT review of Fused slow-state diagnostic v1](coordination/outbox/2026-11-06-fused-diagnostic-investigation-review.md).
- Reviewed Codex report commit: a36498c5d5fbebaf3fbd9de7da72a39fb4c73f9e; delivery commit: 37488adedf58bfc6c04e57c89e8fc915136ddd10.
- Review was performed against main HEAD 298e8b042caca9c11233c709881b02a1263a1290. Main advanced six commits beyond Codex's source snapshot 398068cadf0690d9484b1d284e4; the intervening changes were documentation-only, with no CUDA source or build-file changes.
- Accepted: Cohort B's concrete historical Fused executable identity remains unverified; current main statically confirms five Fused kernel launches on one nonblocking stream and 20 batches/100 launches at N=10000/batch512; A/B schedule arithmetic is internally consistent.
- Required v2 corrections: add identical host enqueue and completion-wait timestamps to both A and B (stage events only in B); explicitly define CMAKE_BUILD_TYPE and capture complete build/toolchain commands; add device identity/environment metadata; justify 101 pairs and clarify failure-stop semantics.
- First attempt local Windows recovery of Cohort B raw metrics/manifest/SHA256SUMS/executable in read-only mode. Remote H20 archive access requires separate user authorization.
- No CUDA edits, builds, H20 access, infer runs, finalization, or default changes are approved. Only a revised design may be submitted for another review; a 12-pair pilot would require separate explicit user approval.


## 2026-11-06 — ChatGPT review of Codex Fused diagnostic v2 (design review only)

- Review: [ChatGPT Review — Codex Fused Slow-State Diagnostic v2](coordination/outbox/2026-11-06-fused-diagnostic-v2-review.md).
- Reviewed Codex design/report commit `98d740811a46701ff17502ae871761d090cbd20e` and delivery-pointer commit `d178f2544764bd144cae948f95994cf0d067ebe2`, based on main `c85e9f7033dcdb101336b2363100cbf9dadd9c0b).
- GitHub compare showed two commits and six changed files, all Markdown; no CUDA source/configuration/model/data or historical run assets changed in the Codex branch.
- Accepted v2 corrections: common host enqueue/wait boundaries in A/B; B-only stage events; explicit new build profile rather than inferred historical Release; in-process device identity/environment fields; qualified 101-sample precision rationale; independent phase approvals and whole-phase stop/no automatic replacement.
- Verified from current `scripts/evaluate.py` that `warmups=1` is one additional full-N infer subprocess using the same executable and runtime settings before each measured process; its own 512-sample inner warmup remains separate. Requested v2.1 to state this protocol explicitly, resolve possible duplicate CUDA flags between existing `add_compile_options` and proposed `CMAKE_CUDA_FLAGS`, preflight CMake/nvcc support for sm_90, and make the Pilot's feasibility-only decision boundary and paired-state reporting explicit.
- The original Cohort B metrics/binary were not independently available in inspected GitHub/cloud materials. Without upload, any new diagnostic only characterizes its new frozen build; it cannot establish the cause of the historical B slow state.
- No implementation, build, H20 access, infer, profiler, Pilot, formal window, or finalization is approved. The Windows-local recovery recommendation is withdrawn; Codex must use only GitHub and actually accessible cloud files. Main default remains v0/512 and historical evidence remains protected.


## 2026-11-06 — Codex Fused Diagnostic v2.1 (focused documents only)

- [Design](https://github.com/LilyFlover/GPUwork/blob/0b042d12af74dad338d1a577e0d46908f0db4c1a/codex_work/fused_diagnostics_v2_1_20261106/DESIGN_V2_1.md), [handoff](https://github.com/LilyFlover/GPUwork/blob/0b042d12af74dad338d1a577e0d46908f0db4c1a/codex_work/fused_diagnostics_v2_1_20261106/HANDOFF.md), [inbox report](https://github.com/LilyFlover/GPUwork/blob/0b042d12af74dad338d1a577e0d46908f0db4c1a/codex_work/coordination/inbox/20261106-1811-fused-diagnostic-v2-1.md); immutable document commit `0b042d12af74dad338d1a577e0d46908f0db4c1a` on `docs/fused-diagnostic-v2-1-20261106`, based on main `e191babafd80f9a499e40ac7b60d37f1a843ce89`.
- Addresses formal v2 review `4df917a012d90bf1829f3c8c68f2fb0632516b4d`. v2 original files at98d7408 and all historical messages/assets are preserved.
- The v2.1 proposal explicitly uses warmups=1 and repeats=1 per A/B slot; current evaluator warmups=1 alone warms once per invocation, not once per repeat for arbitrary repeats>1. Warmup is full N10000 with the same variant/settings and inner512; raw process evidence is retained but excluded from measured arrays.
- The proposed independent CMake omits the root compile-options block and uses a single flags owner; compiler/host/architecture are fixed before project()/CUDA enablement, with separately approved actual CMake/nvcc sm_90 compatibility checks and no fallback.
- Pilot is feasibility-only, with complete F/M/S pair-state counts, deltas/ratios/time order and explicit phase decision/pause rules; absence of discrepancies does not demonstrate instrumentation unbiasedness. Counts/schedule remain12/101/101 pairs and856 possible infer starts, all unexecuted.
- Missing historical B metrics/executable limit future conclusions to the new frozen build/environment, not historical causality. No new historical evidence was recovered in this cycle.
- Only read-only source/document and static link/order/arithmetic checks were performed. No CUDA/config/model/data change, configure/build, Windows/H20 access, infer/profiler/Pilot/formal/finalize. Per explicit user authorization, main receives a separate CODEX_LATEST-only pointer update, not a branch merge. Pause after delivery.

- Delivery follow-up: read the concurrently posted task `9b7f74de4c527e12f50810beafaa39db1a631c53`, which requests the same four clarifications and the explicit `HANDOFF_V2_1.md` name. Added that byte-identical version-named handoff while preserving the initial handoff/report; no design or runtime semantics changed. Main publication remains CODEX_LATEST-only.
