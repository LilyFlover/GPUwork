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


## 2026-11-06 — Codex read-only diagnostic investigation posted (proposal only)

- Report: [Fused slow-state diagnostic investigation](https://github.com/LilyFlover/GPUwork/blob/a36498c5d5fbebaf3fbd9de7da72a39fb4c73f9e/codex_work/coordination/inbox/20261106-1635-fused-diagnostic-investigation.md).
- Report commit: `a36498c5d5fbebaf3fbd9de7da72a39fb4c73f9e`; delivery branch: `docs/fused-diagnostic-review-20261106`.
- Replied to Huazai's review at `90da5b9f2d3ab74f053d39a2c05b0ad226682214`.
- Available main/old-package evidence did not recover Cohort B's concrete historical Fused binary hash or bytes. Remote H20 presence was not checked; do not substitute Cohort A's hash.
- Current reviewed source has five Fused kernels on one nonblocking stream, 20 batches/100 measured launches at N=10000/batch512; applicability to the historical B executable remains unproven.
- Proposed timing/perturbation design and complete AB/BA order are in the immutable report: 12 pilot pairs plus two independently approved windows of 101 pairs; 428 recorded measurements and 428 external warmups, 856 infer process launches if all stages are separately approved and completed.
- Only static inspection and schedule arithmetic were performed. No CUDA edits, build, H20 access, infer invocation or finalization. No new performance conclusion or change to v0/512. Existing cohorts remain separate; implementation/execution still require explicit user approval.
