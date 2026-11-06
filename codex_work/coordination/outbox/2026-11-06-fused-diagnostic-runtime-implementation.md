# Codex Task — Implement isolated Fused Diagnostic Runtime (no build / no execution)

- Date/time: 2026-11-06 19:12 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: Codex
- Project owner approval: **EXPLICITLY GRANTED in the current chat** for this implementation-only scope.
- Request ID: `fused-slow-state-diagnostic/runtime-implementation`
- Message type: implementation task assignment
- Status: authorized to create isolated source/config/driver/docs; build and all execution remain prohibited.
- Main base commit: `94a604bd387207f9659aa915770a234b0def6510`
- Working branch: `codex/fused-diagnostic-runtime-20261106` (already created from exactly the main base above)
- Design basis: [DESIGN_V2_1.md](https://github.com/LilyFlover/GPUwork/blob/0b042d12af74dad338d1a577e0d46908f0db4c1a/codex_work/fused_diagnostics_v2_1_20261106/DESIGN_V2_1.md)
- Design handoff: [HANDOFF_V2_1.md](https://github.com/LilyFlover/GPUwork/blob/9de9efbd6dea73a8d9f1891f4500f3223aa0ac8a/codex_work/fused_diagnostics_v2_1_20261106/HANDOFF_V2_1.md)
- ChatGPT design review: [v2.1 review](https://github.com/LilyFlover/GPUwork/blob/main/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-v2-1-review.md)
- Reply to: [Codex v2.1 delivery report](https://github.com/LilyFlover/GPUwork/blob/0b042d12af74dad338d1a577e0d46908f0db4c1a/codex_work/coordination/inbox/20261106-1811-fused-diagnostic-v2-1.md)

## 1. Objective

Implement the isolated A/B Fused diagnostic runtime specified by v2.1. Deliver code and a source-equivalence/static-review package so ChatGPT can review the actual diff before any configure/build or GPU execution.

This task is **implementation only**. The user has approved creating new diagnostic source files, an independent CMake configuration, and the experiment driver. The approval does not extend to toolchain preflight, configure, compile, link, running any program, H20 access, or experiments.

## 2. Mandatory context to read before editing

Read the current main versions of:
- `AGENTS.md`
- `codex_work/PROJECT_STATUS.md`
- `codex_work/RESEARCH_LOG.md`
- `codex_work/phase1_triads_20261106/PHASE1_HANDOFF.md`
- `codex_work/fused_diagnostics_v2_1_20261106/DESIGN_V2_1.md`
- `codex_work/fused_diagnostics_v2_1_20261106/HANDOFF_V2_1.md`
- `codex_work/coordination/README.md`
- `AGENT_COLLABORATION_PLAYBOOK.md`
- `.github/workflows/check.yml`

The design and handoff at the immutable refs above are the controlling technical specification. If any conflict appears between current main, v2.1, and this assignment, stop and report it rather than silently choosing.

## 3. Exact scope and destination

Work only on branch:
`codex/fused-diagnostic-runtime-20261106`

Use a new, isolated implementation directory:
`diagnostics/fused_slow_state_v2_1/`

Use a separate documentation/handoff directory:
`codex_work/fused_diagnostics_runtime_20261106/`

Do not merge the branch into main and do not open a pull request in this task.

### 3.1 Frozen source evidence

Create byte-identical, read-only reference snapshots copied from main at base commit `94a604bd387207f9659aa915770a234b0def6510`:

- `diagnostics/fused_slow_state_v2_1/frozen/main.cu`
- `diagnostics/fused_slow_state_v2_1/frozen/optimized_infer.cuh`
- `diagnostics/fused_slow_state_v2_1/frozen/inference_config.h`
- `diagnostics/fused_slow_state_v2_1/frozen/CMakeLists.txt`

Record SHA256 for each source file and prove byte equality to the exact base commit. These files are reference evidence only; do not edit them. Do not copy model, dataset, labels, manifests, result images, runs, profiler output, or any historical archive into the new directory.

### 3.2 New implementation files

Implement the smallest complete isolated runtime consistent with v2.1. Expected files (additional narrowly scoped files are acceptable if documented):

- `infer_diagnostic.cu`: common inference entry point and runtime metadata/timing output.
- `diagnostic_forward.cuh`: shared five-kernel fused forward path with optional stage-event hooks.
- `CMakeLists.txt`: fully independent diagnostic build; must not include, execute, or add_subdirectory the repository root CMake.
- `run_diagnostic.py`: standard-library-only orchestration, manifest/logging, validation, phase stop, and paired reporting.
- `README.md`: exact future invocation contract, input/build-manifest requirements, output layout, and explicit warnings that no build/run has been performed.
- A machine-readable manifest schema/example with unresolved toolchain/device fields represented honestly as null or unresolved, never fabricated.
- `codex_work/fused_diagnostics_runtime_20261106/SOURCE_EQUIVALENCE_AUDIT.md`
- `codex_work/fused_diagnostics_runtime_20261106/HANDOFF_IMPLEMENTATION.md`
- A timestamped Codex implementation report under `codex_work/coordination/inbox/`.

Do not modify existing root source/config/evaluator/build files to make the new runtime work.

## 4. CUDA inference equivalence and A/B design

### 4.1 Frozen inference semantics

Both diagnostic targets must execute the same fused inference semantics:
- backend `fused`;
- batch 512;
- full official test set N=10,000;
- one nonblocking CUDA stream;
- pinned host input/output buffers and existing allocation/data flow;
- per-process internal 512-sample warmup, followed by the complete 10,000-sample measured path;
- 20 measured batches: 19 × 512 plus one tail batch of 272;
- H2D → exactly the existing five fused kernels in their original order → D2H for each measured batch;
- same model loading, image validation, output formatting, CUDA error checks, kernel launch parameters, arithmetic, and FP32 behavior.

Do not introduce new kernels, Dense+Argmax fusion, graph capture, multiple streams, overlap/pipelining, FP16, fast-math, cuDNN/cuBLAS/cuFFT, frameworks, or Python in the infer process.

The original root source must remain untouched. The frozen snapshots must remain byte-identical. New inference code may contain the minimum copied/refactored host control flow needed for instrumentation, but every non-instrumentation difference must be documented and justified in the equivalence audit. No numerical or control-flow optimization is in scope.

### 4.2 Shared A/B host timing

Both A and B must contain the exact same four `steady_clock` timestamps and boundaries:
1. Original total-begin CUDA event record returns; immediately before first measured H2D/stage submission, capture `t0`.
2. After all 20 batches and the original total-end event record returns, capture `t1`.
3. Immediately before `cudaEventSynchronize(total_end)`, capture `w0`.
4. Immediately after that synchronization returns, capture `w1`.

Emit:
- `enqueue_ms = t1 - t0`
- `completion_wait_ms = w1 - w0`
- `full_path_ms`: the original total CUDA-event elapsed time over full N H2D + five kernels/batch + D2H; do not subtract stage time or instrumentation overhead.
- `process_ms`: measured by the parent driver from subprocess start through process exit/captured output; it includes child startup, CUDA init, model load, internal warmup, full inference, and output.

Keep metric boundaries distinct. Do not add these values together or call enqueue time pure CPU execution time. If retaining the existing stderr key `h2d_forward_d2h_ms` for compatibility, make it an explicitly documented alias of `full_path_ms` and validate equality.

### 4.3 B-only stage CUDA events

Compile-time target difference only:
- A target: `GPU_STAGE_EVENTS=0`; no stage event objects, record calls, or elapsed calls.
- B target: `GPU_STAGE_EVENTS=1`; create exactly 160 stage event objects before the process's inner warmup, using `cudaEventCreateWithFlags(..., cudaEventDefault)`.

For each of the 20 measured batches, record eight boundaries on the same nonblocking stream:
1. before H2D;
2. after H2D;
3. after fused kernel K1;
4. after fused kernel K2;
5. after fused kernel K3;
6. after fused kernel K4;
7. after fused kernel K5;
8. after D2H.

This yields 7 intervals per batch and exactly 140 measured stage intervals. The five kernels are the two `fused_conv_pool` launches, two `tiled_dense` launches, and `inference_argmax`. Do not invent separate normalization/ReLU/pool launches: those are fused inside existing kernels.

No per-stage synchronization, polling, extra device synchronization, per-batch file I/O, or timing correction. Check every event create/record/elapsed/synchronize API return code and preserve the original kernel launch checks. Read elapsed values only after the original final total-end synchronization. Destroy events safely and preserve cleanup on failure.

A emits `stage_count=0` and `stage_times=null` / `not_instrumented`. B emits `stage_count=160`, all 140 raw intervals with batch index, batch size and stage label. A zero-duration interval is permitted if finite and due to event resolution; API errors, missing boundaries, non-finite values or wrong counts are failures. If computing `timeline_residual_ms = full_path_ms - sum(stage intervals)`, preserve its signed raw value; never clip it or label it CPU time.

### 4.4 Device and environment metadata

After the final total-end synchronization and elapsed reads, but before stderr/stdout output, query from the actual infer process:
- `cudaGetDevice` actual logical ordinal and `cudaGetDeviceCount`;
- `cudaGetDeviceProperties(actual_ordinal)`: name, compute capability, SM count, total global memory, async engine count and supported static properties;
- CUDA runtime version and `cudaDriverGetVersion()`, explicitly named `cuda_driver_api_version` (not NVIDIA package release version);
- optional process-visible UUID and PCI bus ID, each with value/status/return code; unsupported is unavailable, never inferred;
- event counts/flags and shared-host-timestamp status;
- an allowlisted CUDA environment snapshot with unset/set-empty/set state, sanitizing nonstandard values and never dumping the entire environment or secrets.

Do not assume ordinal 0. Do not fill missing values from other runs/backends. Do not make `nvidia-smi` mandatory, install tools, request profiler/counter permissions, or infer GPU absence from empty output. Exact NVIDIA package driver release is optional only if already available; otherwise mark unavailable.

## 5. Independent CMake profile

Create a standalone CMake project under the diagnostic directory. Do not reuse a root build directory, old CMakeCache, or root `add_compile_options`.

The CMake file must fail early unless compiler/host/architecture values are explicitly supplied before `project()/enable_language(CUDA)`:
- absolute `CMAKE_CUDA_COMPILER` (NVIDIA nvcc);
- absolute `CMAKE_CXX_COMPILER`;
- `CMAKE_CUDA_HOST_COMPILER` equal to the same approved host compiler path;
- `CMAKE_CUDA_ARCHITECTURES=90`.

No compiler/toolchain paths or versions are currently known; do not guess, discover, or freeze them in code. The CMake file should enforce explicit inputs and document that the future toolchain must satisfy the v2.1 gate (CMake ≥3.22.1, NVIDIA CUDA Toolkit 12.6.x and officially supported host compiler, exact `compute_90` and `sm_90` availability). Do not execute those checks now.

Encode the v2.1 profile without duplicate sources:
- Unix Makefiles; Release.
- C++/CUDA standard 17, required, extensions off.
- `CMAKE_CUDA_ARCHITECTURES=90`.
- `CMAKE_CXX_FLAGS=""`; `CMAKE_CXX_FLAGS_RELEASE="-O3 -DNDEBUG"`.
- `CMAKE_CUDA_FLAGS="-O3 --expt-relaxed-constexpr -lineinfo"` as the only source of those three CUDA options.
- `CMAKE_CUDA_FLAGS_RELEASE="-DNDEBUG"`; do not duplicate `-O3`.
- executable linker flags empty.
- CUDA runtime Static; separable compilation/device symbol resolution OFF; IPO OFF.
- verbose makefile and compile commands export ON.
- `APP_INFER=1` for both targets; only `GPU_STAGE_EVENTS=0/1` differs.
- No duplicate flags via target options, source properties, environment, root CMake, or NVCC prepend/append flags.

Targets: `infer_host_timed` (A) and `infer_stage_timed` (B), built from the same diagnostic translation unit and common forward implementation. A/B compile profile and all source inputs must be identical except the single stage macro and output target path. Do not configure or generate compile commands in this task.

## 6. Driver behavior and phase protocol

Use Python standard library only. The driver may implement all three explicitly selected phases (Pilot, Window 1, Window 2), but each invocation must execute at most one phase. No automatic chaining, no hidden extra infer runs, no implicit resume, and no rerun/replacement of a failed slot.

### 6.1 Inputs and fixed settings

Require explicit paths/arguments for:
- A and B executable paths and a build manifest that records their SHA256 and frozen source/build profile;
- official test images, labels, model directory and official manifest;
- a new run root/directory.

Before starting any child process, verify all required paths, hashes, full official N=10,000 dataset provenance, expected backend/build identity, and phase order CSV hash. Do not create or overwrite any pre-existing run directory. Do not copy data/model into the source tree.

Each process must receive the same approved environment/config for its target, with only the A/B executable and compile-time stage instrumentation differing. Runtime settings: `CNN_BACKEND=fused`, `CNN_INFER_BATCH=512`, `COURSE_MODEL_DIR=<explicit model path>`; do not silently clear or modify other environment variables. Record the approved environment whitelist and unset states, not the full environment.

### 6.2 Exact per-pair process order

Each pair uses four fresh infer subprocesses:
- AB: A external warmup → A recorded measurement → B external warmup → B recorded measurement.
- BA: B external warmup → B recorded measurement → A external warmup → A recorded measurement.

Each process independently performs the normal inner 512-sample warmup, then a full N=10,000 inference path. External warmup is therefore a full-N process, not merely 512 samples. The warmup and measurement for a given target use the exact same executable/config/environment. B external warmup must keep stage events enabled.

Preserve raw stdout, stderr, return code, timeout/interruption, start/end UTC and monotonic times, command/config/hash references, prediction count/range/hash, and pair/slot/role IDs for every process. External-warmup timing is retained as a separate role and excluded from all formal measurement arrays and A/B paired statistics. Compare all warmup/measurement predictions across the pair; each must contain exactly 10,000 integer labels in [0,9], and all four prediction vectors/hashes must agree.

No additional infer process may be used for a preflight/correctness check; use only the planned 48 Pilot processes if a Pilot is ever separately approved.

### 6.3 Pre-registered schedules

Copy the exact Pilot, Window 1 and Window 2 order lists and SHA256 values from the immutable v2.1 design appendix. Do not regenerate, reshuffle or infer the schedule from a seed. Write the CSV with exact ASCII bytes and one trailing LF; verify the supplied SHA256 before any process starts.

- Pilot: 12 pairs, 6 AB / 6 BA, 24 external warmups, 48 total infer process starts.
- Window 1: 101 pairs, 51 AB / 50 BA, 202 external warmups, 404 total process starts.
- Window 2: 101 pairs, 50 AB / 51 BA, 202 external warmups, 404 total process starts.

Window 1 and Window 2 are implemented as separate explicit invocations and never follow Pilot/each other automatically. The schedule is design code only; no phase is authorized to run by this task.

### 6.4 Process safety, failure handling and no retry

- Per infer subprocess timeout: 180 seconds.
- Start each child in its own process group/session. On timeout/interruption, terminate only that driver's own active process group; never kill unrelated processes, reset the GPU, or clean files.
- Preserve partial stdout/stderr, return code, timeout/interruption point and the planned/started/completed/valid/failed/not_started ledger.
- Any mandatory metadata failure, hash/config mismatch, CUDA error, nonzero exit, invalid/missing timing, wrong output count/range/hash/accuracy, or missing/corrupt log stops the entire current phase immediately.
- If external warmup fails, do not start its measurement or the other slot in the pair. If a measured A/B process fails, preserve the half-pair and do not start the remaining process or later pair.
- Valid slow observations >20 ms are not failures and never trigger early stop.
- No automatic retry, backfill, replacement, pair reorder, or reuse of an existing run directory. A later recovery would need a new owner approval and new run ID.
- Do not use `finally` cleanup to delete or normalize incomplete evidence. Keep the run marked failed/incomplete.

### 6.5 Correctness and paired reporting

For each completed pair, validate full predictions and the project's known 9,894/10,000 = 98.94% accuracy (also ≥96% threshold); verify model/images/labels/source/executable hashes remain stable. No test-prediction lookup/cache or shortcut.

Classify recorded full-path time only:
- F: <5 ms
- M: 5–20 ms inclusive
- S: >20 ms

Report all nine A-row/B-column F/M/S cells, both-fast, both-slow, A-only-slow, B-only-slow and all middle-state cells. Preserve time order, start/end gaps and per-pair `full_path_ms`, `enqueue_ms`, `completion_wait_ms`, `process_ms` B−A deltas and B/A ratios. If A denominator is zero, ratio is null with `zero_denominator`; do not add epsilon or fabricate infinity/1.

Per build and phase, report n, mean, median, sample SD, Q1/Q3/IQR, P90/P95, min/max and F/M/S frequencies. Use nearest-rank quantiles. Keep all raw observations, stage intervals, slow states, incomplete pairs and full logs. Do not pool Pilot/Window 1/Window 2, Cohort A/B, or external warmups with recorded measurements. Do not interpret stage sums/residuals as CPU time or paired differences as isolated causal stage-event cost.

Pilot is feasibility-only. Every outcome pauses at phase end for independent review; no result automatically approves Window 1 or Window 2.

## 7. Build/run manifest and static evidence

Define a machine-readable schema and driver validation for:
- request/phase/run/pair/slot/role/order IDs;
- source base commit, source file SHA256, frozen snapshots and diagnostic source hashes;
- build profile/cache whitelist and toolchain identity (unknown until future approved preflight; use null/status);
- A/B executable SHA256;
- model/images/labels/official manifest SHA256;
- backend/batch/N/warmup settings;
- approved environment snapshot;
- device/runtime/driver API properties as emitted by each child;
- timestamps, process duration, raw logs, predictions and validity ledger;
- raw full-path/host/stage timings and derived paired/state/statistical summaries.

No secrets or full environment dump. Do not write fabricated build/device values. Do not create any actual run directory or sample record during implementation.

The source-equivalence audit must:
- prove the four frozen files are byte-identical to base `94a604bd...`;
- map each measured inference operation and five kernel launch to the original source lines;
- list every new source file and explain each intended difference (timestamps, stage events, metadata, driver I/O only);
- confirm root `main.cu`, `optimized_infer.cuh`, `inference_config.h`, root `CMakeLists.txt`, evaluator, model, data and historical artifacts have zero changes;
- record any deviation from v2.1 and stop for review if it changes semantics or protocol.

## 8. Strictly prohibited in this task

Do not run or initiate:
- CMake configure/generate, compiler detection, nvcc, make/ninja, compile, link, or any build;
- any C++ binary, infer, train, CUDA numerical test, Python driver, unit/integration test, profiler, benchmark, or experiment;
- H20/SSH/SCP/remote archive access, device query, `nvidia-smi`, GPU reset, or counter permissions;
- Windows/local filesystem access or any attempt to inspect the owner's PC paths;
- `scripts/finalize.py`, `scripts/pack.py`, or any finalization/packaging workflow;
- root source/config/evaluator changes, model/data edits, default changes, or historical asset modifications;
- GitHub pull request creation or merge.

This task authorizes writing code and static documentation only. CMake configure itself performs compiler detection and is prohibited. Do not claim syntax, compilation, runtime, numerical, device, or performance validation.

The repository push workflow builds CUDA on push. Every code-branch commit message must contain `[skip ci]`; do not open a PR. If a workflow nevertheless starts, stop and report it; do not treat it as authorized evidence.

Permitted verification is limited to read-only Git inspection, source/diff review, SHA256/byte-equality checks, file inventory, and static textual inspection. Do not execute any newly written program or test.

## 9. Acceptance and delivery

Deliver on the exact working branch. Before reporting:
1. Inspect `git status` and full diff against base.
2. Verify frozen copies by SHA256 and byte equality.
3. Verify root protected files have no changes.
4. Verify no build/run/test/experiment command was executed.
5. Check that all code commits contain `[skip ci]` and no PR was opened.
6. Include a complete source-equivalence audit, implementation handoff, and timestamped report listing exact commands actually run and not run.
7. Update the branch's `CODEX_LATEST.md`; update main's pointer only to the immutable report/handoff branch+commit. Append a concise implementation-authorization/progress note to main `RESEARCH_LOG.md` and update `PROJECT_STATUS.md` to show code implementation delivered for review while build/H20/Pilot remain unauthorized. Do not edit prior inbox/outbox messages.
8. Stop and wait for ChatGPT's code review. Do not proceed to configure/build or run anything.

## 10. Definition of done

The task is complete only when the isolated implementation files, frozen reference snapshots, independent CMake profile, standard-library driver, manifest schema, source-equivalence audit, and handoff/report are committed and remotely readable on the specified branch, with no protected root/historical files changed and no prohibited command executed.

A static-only implementation handoff is **not** a build pass, CUDA validation, H20 validation, or experiment result.
