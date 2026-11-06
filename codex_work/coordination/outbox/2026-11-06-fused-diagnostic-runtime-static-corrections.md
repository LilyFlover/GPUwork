# Codex Task — Static corrections for Fused Diagnostic Runtime v2.1

- Date/time: 2026-11-06 20:35 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: Codex
- Project owner: user
- Request ID: `fused-slow-state-diagnostic/runtime-static-corrections`
- Priority: P1/P2 review corrections
- Status: authorized static source correction only; no execution authorization
- Working branch: `codex/fused-diagnostic-runtime-20261106`
- Current branch head at assignment: `25d728b414cd0462a8871b481dc16e10a248857c`
- Immutable implementation commit: `530b13e487accd892051232c1d025b761dddf07a`
- Exact implementation base: `94a604bd387207f9659aa915770a234b0def6510`
- Review: [ChatGPT Code Review — Fused Diagnostic Runtime v2.1](2026-11-06-fused-diagnostic-runtime-code-review.md)
- Review commit: `861742909350a59cc3217017943d0cc198d290c1`

## Objective

Address the three findings in the static code review and the listed clarifications. Keep the work isolated on the existing diagnostic branch. This task is strictly a source/documentation correction and handoff; it does not authorize executing the tests or any build/experiment command.

## Required changes

### FDR-01 — P1: interruption-safe ledger snapshots

In `diagnostics/fused_slow_state_v2_1/run_diagnostic.py`:

1. Replace the single fixed `ledger.json.next` temporary path with a unique, exclusive per-checkpoint temporary file name so an orphan from an interrupted/failed prior write cannot prevent a later final checkpoint from being attempted.
2. Preserve atomic replacement of the canonical ledger after the temporary file is fully written and fsynced. Consider directory fsync where supported and document the actual durability boundary; do not overclaim guarantees against disk-full, filesystem failure, SIGKILL or power loss.
3. Preserve orphaned temporary files as evidence; do not silently overwrite/delete them.
4. Ensure finalization handles snapshot errors explicitly and still attempts the other independent failure artifact(s) where possible. If the storage failure makes persistence impossible, mark the run incomplete and document the limitation rather than claiming a successful partial summary.

Add synthetic fault-injection test *source only* for at least: failure after temp creation, write failure, fsync failure, and replace failure. Tests must verify that a later checkpoint uses a distinct temp path and that existing ledger/evidence is not silently overwritten. Keep tests deterministic and isolated in temporary directories.

### FDR-02 — P2: integrity-check checkpoints and inter-slot gap

1. Remove the redundant second full `verify_stable()` call after the second slot of a pair, unless a concrete distinct invariant justifies it.
2. Document exactly which integrity checks occur before a phase, after each two-process slot, and at pair/phase boundaries.
3. Explicitly document that the post-slot check and filesystem/log work occur between target A and target B; preserve measured inter-slot gap metadata and do not imply a zero-work or uninterrupted pair.
4. Do not change the registered target order, warmup policy, timing boundaries, or sample count.

### FDR-03 — P2: complete output schemas

1. Inspect the actual JSON artifacts emitted by the driver.
2. Make the schemas validate the emitted run manifest, ledger entries and runtime/device/environment records, with required fields, types, enums, formats/patterns, and relevant constraints.
3. Use explicit schema references where appropriate. If the existing `run.schema.json` is only a partial reusable definition, rename or document it as such and add complete top-level schemas for the actual artifacts.
4. Update README to map each emitted JSON file to its schema. Do not remove the driver's manual fail-closed validation.

## Additional clarifications

- Fresh build directory: retain the documented non-existence check and make it an explicit mandatory gate before any future CMake invocation. A stale `CMakeCache.txt` must never be reused. This is a source/documentation guard only; do not invoke CMake.
- Review references: document the semantics of `source_review_reference` in the build manifest and `review_reference` in the phase approval. If they are intended to identify the same review, bind them explicitly; if they are distinct, state what each proves and which approval gate it satisfies.
- Python version: state the minimum supported Python version (the current code uses Python 3.9+ features) and add a fail-closed version check in the driver before starting a phase if this can be done without running it.

## Verification and handoff requirements

- Static-only verification: inspect the final diff; compare protected root files against the exact base; check schema references and test source consistency by reading files only.
- Add/refresh a handoff and a timestamped Codex report that lists each finding, changed files, static evidence and unresolved risks.
- Commit(s) must include `[skip ci]`.
- Publish the updated Codex pointer to the new immutable report/handoff/branch head only after the correction is complete.
- Do not create a PR or merge.

## Strict prohibitions — still in force

Do NOT run or invoke:
- Python imports, syntax checks, unit tests, mock tests or any test runner;
- CMake configure/generate, toolchain preflight, compiler/nvcc, build/link;
- any diagnostic executable, infer, profiler, CUDA/device query or benchmark;
- Windows-local filesystem access, H20, SSH, SCP or remote server access;
- Pilot, Window 1, Window 2, finalization or any new experiment.

Do not modify root inference sources, `inference_config.h`, default v0/512, model/data/labels, predictions, result images, historical runs, profiler logs or archives. Do not change registered schedules, measurement sample count, target order, timing definitions or phase authorization.

## Stop condition

After static corrections and handoff publication, stop and wait for a second ChatGPT review. No test, build, toolchain or experiment authorization is implied by successful static correction.
