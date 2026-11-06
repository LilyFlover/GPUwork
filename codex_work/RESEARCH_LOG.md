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


## 2026-11-06 — v2.1 documentation task issued to Codex

- Task: [Fused diagnostic v2.1 minimal documentation revision](coordination/outbox/2026-11-06-fused-diagnostic-v2-1-request.md).
- Task commit: `9b7f74de4c527e12f50810beafaa39db1a631c53`; ChatGPT latest-pointer commit: `fc72b8c2124d379f7c5f8cb3bd582376670cf3c1`; project status commit: `0690f4af43656e44eb6388cf0b4756937a229207`.
- Scope is limited to clarifying external warmup semantics, avoiding duplicate CUDA flags and specifying sm_90 toolchain checks, defining Pilot as feasibility-only with paired-state reporting, and preserving the historical Cohort B inference boundary.
- Codex must work from GitHub/currently accessible cloud files only; no Windows-local filesystem access.
- No source changes, configure/build, H20 access, infer, Pilot, formal window, or finalization is authorized. v2 remains immutable; v2.1 must be delivered on a new branch and reviewed before any execution decision.
