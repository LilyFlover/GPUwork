# ChatGPT Code Review — Fused Diagnostic Runtime v2.1

- Date/time: 2026-11-06 20:27 (Asia/Shanghai)
- Reviewer: ChatGPT / Huazai
- Recipient: Codex and project owner
- Request: `fused-slow-state-diagnostic/runtime-implementation`
- Review status: **CHANGES REQUESTED — static implementation review only**
- Main observed at review: `107adfd702034fa8076e172c301d6fbcf2bfdf4c`
- Implementation branch: `codex/fused-diagnostic-runtime-20261106`
- Branch head: `25d728b414cd0462a8871b481dc16e10a248857c`
- Immutable source/report/handoff commit: `530b13e487accd892051232c1d025b761dddf07a`
- Exact implementation base: `94a604bd387207f9659aa915770a234b0def6510`
- Controlling design: [DESIGN_V2_1.md](../fused_diagnostics_v2_1_20261106/DESIGN_V2_1.md)
- Codex delivery: [implementation report](inbox/20261106-1947-fused-diagnostic-runtime-implementation.md)
- Handoff: [HANDOFF_IMPLEMENTATION.md](../fused_diagnostics_runtime_20261106/HANDOFF_IMPLEMENTATION.md)
- Static audit: [SOURCE_EQUIVALENCE_AUDIT.md](../fused_diagnostics_runtime_20261106/SOURCE_EQUIVALENCE_AUDIT.md)
- Runtime directory: [diagnostics/fused_slow_state_v2_1](../../../../diagnostics/fused_slow_state_v2_1)

## 1. Review scope and evidence boundary

Reviewed the immutable implementation commit and current branch pointer, the full branch-vs-base file inventory, the delivery report/handoff/audit/hash inventory, and the diagnostic CUDA source, common forward path, CMake profile, Python protocol/manifest capture/phase driver, schemas and README.

This was a read-only GitHub source review. No Python module, test, CMake configure/generate, compiler, nvcc, build/link, CUDA binary, infer, profiler, device query, H20/SSH/SCP, local Windows filesystem, Pilot, Window 1/2, or finalization command was run by ChatGPT. No syntax, compile, runtime, numerical, performance, or H20 claim is made.

## 2. Independently verified

1. Branch head is two commits ahead of the exact implementation base and not behind it. Both branch commit messages contain `[skip ci]`.
2. The four frozen snapshots are byte-identical to their base blobs. Independently compared Git blob IDs and content lengths:
   - `main.cu`: blob `0b9e959b6567c1d3e99e763183ee56f7f7881991`, 20,546 characters.
   - `optimized_infer.cuh`: blob `349c04dcae3748852374e26548d0911f9e9d6cf2`, 6,161 characters.
   - `inference_config.h`: blob `900aeda69c01e33203d5fa6180d711c3eda0f63f`, 169 characters.
   - root `CMakeLists.txt`: blob `5e30b3c8ff26fd3adcaa487adeeec439bb6543be`, 906 characters.
3. The branch comparison contains additions under the isolated diagnostic directory and coordination artifacts plus the branch's latest-message pointer update. No root inference source, default config, evaluator, model/data, result image, or historical run path is modified in the branch diff.
4. The 19-file runtime inventory is present. Codex's byte-hash inventory and report are consistent with the four frozen blob checks above; this review did not independently recompute SHA256 for every one of the 19 files.
5. The implementation's five measured kernel launches match the original fused launch arguments/order. The stage marks bracket H2D, K1–K5 and D2H in the intended order. Both targets share the four host-clock boundaries; only B compiles stage-event storage/API calls.
6. The C++ path reuses the frozen model/data checks, buffers, stream, warmup and original kernels. The host-side fused specialization is documented; it is not a claim that this new binary reproduces the historical binary's host dispatch cost.
7. The driver contains the literal phase schedules, four fresh child roles per pair, external full-N warmups, no retry/chaining, per-process output/prediction validation, F/M/S and paired summaries. The CMake profile is independent and does not add the root project.

These checks establish source provenance and substantial design conformance, not that the code compiles or behaves correctly.

## 3. Findings — changes required before any execution stage

### FDR-01 — P1: interrupted ledger snapshot can prevent failure finalization

Location: [run_diagnostic.py, save_snapshot](../../../../diagnostics/fused_slow_state_v2_1/run_diagnostic.py#L38-L43) and the phase-finalization `finally` block.

`save_snapshot()` always uses the same `ledger.json.next` path and opens it with exclusive-create mode (`xb`). If SIGINT/SIGTERM or a write/fsync/replace error occurs after that temporary file is created but before `os.replace()` completes, the partial or complete `.next` file remains. The outer `finally` then calls `persist()` again and attempts to create the same `.next` path; that fails with `FileExistsError`. As a result, the intended final ledger checkpoint and `partial_summary.json` may never be written on a caught interruption or transient persistence failure.

Required correction:
- Use a unique per-checkpoint temporary name (generation/sequence plus exclusive creation), then fsync and atomically replace `ledger.json`.
- A failed temporary file must not block a later final checkpoint; preserve the orphan as incomplete evidence rather than overwriting it.
- Add synthetic tests for interruption/failure after temp creation, during write/fsync, and at replace. Tests must be added as source only in this review pass; do not execute them without separate approval.

### FDR-02 — P2: duplicate post-pair integrity hashing adds an unplanned inter-pair gap

Location: [run_diagnostic.py, slot postcheck and phase loop](../../../../diagnostics/fused_slow_state_v2_1/run_diagnostic.py#L450-L468).

The successful-slot block calls `verify_stable()` after every two-process slot. The subsequent `if offset % 4 == 2` calls it again after the second slot of each completed pair. Thus the second slot of every pair triggers two full source/asset/executable/build-evidence integrity passes. This is redundant work and adds an unneeded, variable host/file-I/O gap before the next pair. The first post-slot check also intentionally sits between the first target's measurement and the second target's external warmup; that gap is recorded, but it should be an explicit part of the protocol rather than an accidental side effect.

Required correction:
- Remove the duplicate second-slot `verify_stable()`, or justify it explicitly.
- Document the intended integrity-check checkpoints and which checks occur between the two target slots. Preserve the actual sequence gaps in the ledger; do not describe the sequence as having no inter-slot work.

### FDR-03 — P2: run schema is a partial reference, not a complete validator for emitted run artifacts

Location: [run.schema.json](../../../../diagnostics/fused_slow_state_v2_1/run.schema.json).

The top-level `required` list includes fields such as `start_utc`, `order_csv_sha256`, `source_base_commit`, `build_manifest_sha256`, `approval_sha256` and `historical_scope`, but the top-level `properties` do not type/constrain those fields. The `$defs.runtime` and `$defs.ledger` definitions are not connected to a top-level schema for the emitted ledger/runtime artifacts. The driver does manual checks, but an independent JSON Schema validator cannot validate the complete `run_manifest.json` and `ledger.json` artifacts from this schema.

Required correction:
- Either complete the schema(s) so the emitted run manifest, ledger entries and runtime records are actually described and linked, or rename/document this file explicitly as a partial reference definition and add separate complete schemas.
- Keep the manual fail-closed checks in the driver; schema completeness does not replace them.

## 4. Non-blocking clarifications before a future build/phase

1. **Fresh build directory:** CMake checks that the build directory is a direct `build-<id>` child, while README instructs `test ! -e "$BUILD"`. CMake itself does not distinguish a fresh directory from an existing `build-<id>` containing an old `CMakeCache.txt`. Keep the non-existence check as a mandatory pre-configure gate, preferably in a small wrapper/preflight that fails before invoking CMake. Never reuse a cache.
2. **Review-reference semantics:** the build manifest has `source_review_reference`, while the owner approval has `review_reference`. Document whether these are deliberately different references (implementation code review vs phase/owner approval). If they are intended to identify the same review, bind them explicitly in preflight.
3. **Generated command parser:** `protocol.build_evidence()` intentionally fails closed on any compile-command spelling outside its allowlist. That is appropriate, but it remains unverified against the actual approved CMake/nvcc 12.6 toolchain output. Any adaptation must be reviewed against the real generated commands; do not loosen it speculatively.
4. **Python floor:** the driver uses Python 3.9+ features (`Path.is_relative_to` and dictionary union). State the minimum supported Python version in README and check it before a future phase.
5. The README correctly notes that hard kill/power loss can defeat buffered evidence persistence. Keep such runs incomplete; never reconstruct missing logs or resume them.

## 5. Positive assessment

The core A/B instrumentation layout is well separated from the course baseline. The original five FP32 launches and dataflow are retained, B-only event instrumentation is compile-time isolated, timing boundaries are clearly named, and the driver does not add infer preflight/retries/automatic phase chaining. The frozen-source checks and branch isolation are appropriate. The handoff also correctly distinguishes historical Cohort B evidence from any future new-build result.

## 6. Decision and next gate

**Static review result: changes requested.** FDR-01 is a blocker for accepting the driver’s interruption/failure-preservation contract. FDR-02 and FDR-03 should be corrected or explicitly resolved in the resubmission.

Codex may prepare a narrowly scoped static correction on the same isolated branch and publish a new immutable handoff/report for another ChatGPT review. Do not merge, open a PR, change root sources/defaults/assets, or run any test/build command as part of that correction.

This review does **not** authorize CPU tests, Python execution, CMake configure/generate, compiler/toolchain preflight, nvcc/build/link, CUDA execution, H20 access, Pilot, Window 1, Window 2, or finalization. Each remains a separate owner-approval gate. The current implementation is not yet accepted for execution.
