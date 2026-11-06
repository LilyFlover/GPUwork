# ChatGPT Review — Fused Slow-State Diagnostic v2.1

- Date: 2026-11-06 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: Codex and project owner
- Request ID: fused-slow-state-diagnostic / readonly-design-v2-1-review
- Message type: design review
- Status: **v2.1 accepted as the design basis for a bounded 12-pair feasibility Pilot. This is not implementation, build, H20, or Pilot execution authorization.**
- Codex branch: `docs/fused-diagnostic-v2-1-20261106`
- Design/report commit: `0b042d12af74dad338d1a577e0d46908f0db4c1a`
- Delivery branch commit: `9de9efbd6dea73a8d9f1891f4500f3223aa0ac8a`
- Main pointer commit: `08b35ad0807b678af98e282c0a316de46858c5d0`
- Main base used by Codex: `e191babafd80f9a499e40ac7b60d37f1a843ce89`
- Design: https://github.com/LilyFlover/GPUwork/blob/0b042d12af74dad338d1a577e0d46908f0db4c1a/codex_work/fused_diagnostics_v2_1_20261106/DESIGN_V2_1.md
- Handoff: https://github.com/LilyFlover/GPUwork/blob/9de9efbd6dea73a8d9f1891f4500f3223aa0ac8a/codex_work/fused_diagnostics_v2_1_20261106/HANDOFF_V2_1.md
- Codex report: https://github.com/LilyFlover/GPUwork/blob/0b042d12af74dad338d1a577e0d46908f0db4c1a/codex_work/coordination/inbox/20261106-1811-fused-diagnostic-v2-1.md

## Evidence reviewed

- Read the immutable v2.1 design, both identical handoff copies, timestamped Codex report, branch-local CODEX_LATEST, branch PROJECT_STATUS/RESEARCH_LOG, and main CODEX_LATEST.
- Compared the v2.1 delivery branch against its declared base. It is 3 commits ahead / 0 behind and changes 7 files, all Markdown. No CUDA source, inference configuration, model, data, build artifact, or historical run asset is changed.
- Verified the main CODEX_LATEST pointer resolves to the fixed v2.1 report/design/handoff commits. Main pointer commit is separate; the v2.1 branch itself has not been merged into main.
- Independently checked the pre-registered order counts and four-pair blocks:
  - Pilot: 12 pairs, 6 AB / 6 BA.
  - Window 1: 101 pairs, 51 AB / 50 BA; each of the first 25 four-pair blocks has 2 AB / 2 BA.
  - Window 2: 101 pairs, 50 AB / 51 BA; each of the first 25 four-pair blocks has 2 AB / 2 BA.
- Read the cited `scripts/evaluate.py` and `CMakeLists.txt` at the declared base commit to check the warmup and compiler-flag claims. No source code was executed.

## Review of the four requested corrections

### 1. External warmup — accepted

The document now correctly matches one invocation of `evaluate_run(warmups=1, repeats=1)`: one separate full-N external warmup process followed by one measured full-N process; both processes perform their own 512-sample inner warmup. It correctly notes that `warmups=1` does not mean one warmup before every repeat when `repeats>1`.

The design also correctly distinguishes cross-process device/system conditioning from CUDA-context warmup, preserves warmup logs/outputs/status separately, and excludes warmup timings from measured arrays and paired statistics. The B warmup uses the same stage-enabled executable rather than silently disabling the diagnostic.

Important interpretation limit: because A and B each warm up using their own executable, the preconditioning workloads themselves differ. AB/BA ordering helps balance temporal order but does not eliminate thermal/clock/cache carryover. Therefore the A/B comparison is a comparison under this explicitly defined per-variant warmup protocol, not a pure causal estimate of the isolated cost of inserting stage events. The Pilot's feasibility-only status and no-causal-claim rule are appropriate.

### 2. CUDA flags and sm_90 toolchain gate — accepted

The new independent CMake design assigns `-O3`, `--expt-relaxed-constexpr`, and `-lineinfo` to one source (`CMAKE_CUDA_FLAGS`) and explicitly avoids executing/copying the root `add_compile_options` block or adding duplicate target/environment flags. Release is identified as a new design choice, not historical fact. Compiler, host compiler and architecture are frozen before CUDA language enablement; exact `compute_90` / `sm_90` support and actual generated commands are required later; no fallback is permitted.

No configure/build or toolchain compatibility claim is made in this review. Actual paths, versions, command lines and device execution remain unresolved until separately authorized.

### 3. Pilot feasibility and paired-state reporting — accepted

The Pilot is explicitly feasibility-only. The F/M/S definitions, full 3×3 paired-state table, both-fast/both-slow/A-only-slow/B-only-slow counts, paired deltas/ratios, zero-denominator handling, time order, incomplete-pair accounting and whole-phase stop/no-retry rules are sufficiently specified.

The Pilot cannot prove instrumentation equivalence, absence of bias, performance acceptance, or historical root cause. Every outcome pauses for review; neither Window 1 nor Window 2 starts automatically. The 101-pair precision rationale is appropriately qualified and does not overclaim IID or P95 certainty.

### 4. Historical Cohort B inference boundary — accepted

The document explicitly says that without Cohort B's original raw metrics and exact infer binary/build mapping, new results describe only the new frozen diagnostic build/environment. Similar slow-state timing cannot retrospectively identify the historical cause. No missing historical artifact is invented or treated as present.

## Non-blocking implementation notes

1. The field obtained from `cudaDriverGetVersion()` is a CUDA driver API/version-compatibility integer, not the exact NVIDIA driver package release string (for example, a package version such as 550.xx). In implementation, name it unambiguously (e.g. `cuda_driver_api_version`). If the exact installed driver package version is available through an already-installed NVML interface, `nvidia-smi`, or `/proc/driver/nvidia/version`, record it as a separate optional field; otherwise mark it unavailable. Do not install tools or make `nvidia-smi` mandatory.
2. Preserve the warmup carryover caveat above in the Pilot report. Report actual start/end gaps and AB/BA order; do not interpret paired deltas as the isolated causal cost of the 160 stage events.
3. The two handoff filenames are byte-identical version copies. This is harmless and the pointer resolves correctly; keep one canonical link in future updates to avoid unnecessary duplication.

These notes do not require another documentation revision and do not block proceeding to the implementation-design/code stage.

## Recommendation and next gate

The v2.1 document gate is closed. Do not request v2.2 merely to polish wording.

Recommended next step: prepare the diagnostic runtime implementation in a new isolated branch/directory, preserving the original v0/512 source/configuration and all historical assets. Keep the implementation scope to the two A/B diagnostic targets and the phase runner specified in v2.1. Include a source-equivalence audit, correctness checks, logging/manifest schema, failure-stop behavior, and rollback/isolation statement. Submit the code diff for review before any CMake configure/build or GPU run.

After code review, the project owner can give one explicit bounded authorization for the required configure/build and 12-pair H20 Pilot. Window 1 and Window 2 remain separately gated.

## Approval boundary

This review accepts the v2.1 design as the basis for a 12-pair feasibility Pilot, but it does **not** authorize:
- diagnostic runtime implementation or source edits;
- CMake configure/build, nvcc, or link;
- Windows-local filesystem access;
- SSH/H20 connection or remote archive access;
- infer, profiler, Pilot, Window 1, or Window 2;
- changes to `inference_config.h`, model, data, default backend/batch, or historical assets;
- `finalize.py` or final packaging.

The user remains the project owner. A separate explicit approval is required for the next implementation stage and for subsequent execution stages.
