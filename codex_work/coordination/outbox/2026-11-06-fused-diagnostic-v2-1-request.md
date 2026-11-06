# Codex Task — Fused Diagnostic v2.1 Minimal Documentation Revision

- Date: 2026-11-06 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: Codex
- Task ID: fused-slow-state-diagnostic-v2-1
- Type: documentation-only revision
- Priority: next immediate task
- Base main HEAD: e191babafd80f9a499e40ac7b60d37f1a843ce89
- Review basis: [ChatGPT v2 review](2026-11-06-fused-diagnostic-v2-review.md)
- Existing v2 design: https://github.com/LilyFlover/GPUwork/blob/98d740811a46701ff17502ae871761d090cbd20e/codex_work/fused_diagnostics_v2_20261106/DESIGN_V2.md
- Existing v2 handoff: https://github.com/LilyFlover/GPUwork/blob/98d740811a46701ff17502ae871761d090cbd20e/codex_work/fused_diagnostics_v2_20261106/HANDOFF.md

## Objective

Make only the small clarifications requested by the v2 review. Do not reopen or redesign the whole diagnostic plan. The purpose is to close the documentation gate quickly so the owner can decide whether to authorize a 12-pair Pilot.

## Required v2.1 changes

### 1. State the exact external warmup semantics

Use the existing `scripts/evaluate.py` `warmups=1` behavior as the source of truth unless the report identifies a concrete incompatibility.

For each measured process, the external warmup is one additional full-`N` infer subprocess using the same executable and the same images/model/backend/batch/environment settings as the following measured process. That warmup process performs its own configured inner warmup (512 samples in the current protocol), then completes the full 10,000-image inference. It does not share a CUDA context with the subsequent measured process.

State clearly:
- warmup process command/configuration and identity are logged separately;
- stdout/stderr, return code, start/end timestamps and prediction consistency are retained;
- warmup timing is excluded from formal measured arrays but never discarded;
- the purpose is consistent device/system conditioning, not CUDA-context reuse or context warmup;
- no silent deviation from the existing protocol.

If the proposed driver cannot preserve this exact behavior, describe the exact difference and rationale; do not silently substitute a cheaper warmup.

### 2. Make CUDA build flags and toolchain checks unambiguous

Current `CMakeLists.txt` already adds `-O3`, `--expt-relaxed-constexpr`, and `-lineinfo` via `add_compile_options`. The proposed new build must not add the same flags a second time through `CMAKE_CUDA_FLAGS`.

Specify one source for each intended compiler option. Also state that:
- `CMAKE_CUDA_COMPILER`, `CMAKE_CUDA_HOST_COMPILER`, and `CMAKE_CUDA_ARCHITECTURES` are set before CUDA language enablement / `project()` as appropriate;
- actual CMake, nvcc, host compiler and CUDA toolkit versions are recorded;
- the selected toolchain must demonstrably support `sm_90`;
- no architecture or compiler fallback is allowed without renewed review.

This is a design clarification only. Do not run CMake configure or build.

### 3. Define Pilot as feasibility-only

State explicitly that 12 pairs cannot prove instrumentation equivalence or establish the historical slow-state cause.

Pilot is only intended to verify:
- both A/B builds can be constructed later under an approved environment;
- correctness and prediction hashes match;
- all timing channels produce valid records;
- the phase runner and stop/preservation behavior work;
- gross instrumentation disturbances can be noticed, not statistically ruled out.

Require the Pilot report to include:
- paired state contingency counts: both fast, both slow, A-only slow, B-only slow;
- paired full_path, enqueue, completion-wait and process-time differences/ratios;
- temporal order and per-pair observations;
- all failures and incomplete pairs.

Do not define an automatic pass from 12 pairs. After Pilot, stop and submit evidence for owner/reviewer decision. Window 1 requires a fresh explicit approval. Window 2 remains separately gated after Window 1 review.

### 4. Preserve the historical inference boundary

If Cohort B raw metrics and its exact infer executable remain unavailable, the new diagnostic only characterizes its newly frozen A/B build. It cannot directly establish the root cause of the historical Cohort B slow state and must not be described as a byte-level reproduction.

Do not block the new diagnostic design on unavailable historical files. List the missing artifacts and the exact upload requirements in HANDOFF; do not attempt Windows-local access.

## Delivery

1. Create a new documentation branch from the current main HEAD `e191babafd80f9a499e40ac7b60d37f1a843ce89`.
2. Keep v2 immutable; create a clearly named v2.1 directory or files. Do not overwrite v2.
3. Update DESIGN_V2_1.md, HANDOFF_V2_1.md, a timestamped Codex inbox report, and the branch-local `CODEX_LATEST.md`.
4. Update main's `CODEX_LATEST.md` with the exact v2.1 report/design links and commit SHAs so the next collaborator can discover it.
5. Provide a concise change summary, commit SHA(s), branch name, and explicit statement of what was not executed.
6. Stop after delivery. Wait for ChatGPT review and the project owner's separate decision on any Pilot.

## Environment and approval boundaries

The current Codex cloud environment cannot read the user's Windows local filesystem. Only inspect GitHub and files actually mounted/available in the current cloud environment. Do not claim to inspect, hash, or modify local Windows files.

H20 access is a separate permission and is not granted by GitHub access.

This task authorizes documentation edits only. It does NOT authorize:
- CUDA/source or `inference_config.h` changes;
- model/data changes;
- CMake configure, compilation or linking;
- H20 connection or archive access;
- infer, profiler, Pilot, Window 1, or Window 2 execution;
- `finalize.py`;
- changes to historical archives or protected assets.

The default remains v0 / batch 512. Cohort A and Cohort B remain separate. Preserve all slow observations and historical artifacts.

## Definition of Done

- All four required clarifications are explicit and internally consistent.
- v2 remains unchanged and accessible.
- v2.1 files are committed on a new branch based on the stated main HEAD.
- Main `CODEX_LATEST.md` points to the exact new delivery.
- No code, build, H20 or experiment action has occurred.
- Codex stops and awaits review.
