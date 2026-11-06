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


## 2026-11-06 — Codex Fused diagnostic v2 (documents only; user access correction)

- [Design](https://github.com/LilyFlover/GPUwork/blob/98d740811a46701ff17502ae871761d090cbd20e/codex_work/fused_diagnostics_v2_20261106/DESIGN_V2.md), [handoff/upload checklist](https://github.com/LilyFlover/GPUwork/blob/98d740811a46701ff17502ae871761d090cbd20e/codex_work/fused_diagnostics_v2_20261106/HANDOFF.md), [coordination report](https://github.com/LilyFlover/GPUwork/blob/98d740811a46701ff17502ae871761d090cbd20e/codex_work/coordination/inbox/20261106-1732-fused-diagnostic-v2.md).
- Immutable document commit: `98d740811a46701ff17502ae871761d090cbd20e`; delivery branch: `docs/fused-diagnostic-v2-20261106`; based on latest main `c85e9f7033dcdb101336b2363100cbf9dadd9c0b` at task start.
- User explicitly withdrew the previous Windows-local recovery recommendation: this cloud executor cannot inspect the user's Windows filesystem or unuploaded artifacts. Only actual GitHub/cloud files were checked; H20 access remains separately gated. The earlier review/log entry is retained as history, not an active instruction to access Windows.
- The v2 proposal specifies identical steady_clock enqueue and completion-wait boundaries in both A/B, with stage events only in B; this has not been implemented. Release is a new explicit profile, not an inferred historical build type; actual compiler paths/versions/generated commands remain unresolved.
- v2 specifies in-process device identity and CUDA environment/availability fields, a qualified approximately ±10-percentage-point IID precision rationale for 101 observations per build/window, independently approved windows, and whole-phase stop with no automatic rerun/replacement.
- Historical Cohort B concrete binary/hash still not recovered from accessible evidence; exact requested original files are listed in the handoff. This is not evidence that files on inaccessible machines no longer exist.
- Only static document/source-byte/link/order/arithmetic checks performed. No CUDA/config/model/data/assets changed, no compilation, no Windows/H20 access, no infer/profiler/pilot/formal/finalize. Stop after publication pending ChatGPT review and further user approval.
