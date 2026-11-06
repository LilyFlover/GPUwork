# Fused Diagnostic Runtime — implementation handoff

Date: 2026-11-06 UTC. Sender: Codex. Recipient: Huazai / project owner.
Request: fused-slow-state-diagnostic/runtime-implementation.
Status: **isolated source implementation delivered for code review; all execution unauthorized**.
Branch: codex/fused-diagnostic-runtime-20261106, base 94a604bd387207f9659aa915770a234b0def6510.

Read [SOURCE_EQUIVALENCE_AUDIT.md](SOURCE_EQUIVALENCE_AUDIT.md), [SOURCE_HASHES.json](SOURCE_HASHES.json), then [runtime README](../../diagnostics/fused_slow_state_v2_1/README.md). This handoff contains no experiment results.

## Delivered

- Four immutable frozen source snapshots and actual SHA256/byte-equivalence evidence.
- Common A/B CUDA TU and five-launch forward path; original kernels remain included unchanged.
- Both host timestamp channels; B-only160 events/140 intervals, signed residual, total alias, actual infer device/API/runtime/env metadata.
- Independent CMake explicit compiler/host/90-before-project, new Release profile, single flag sources, future architecture compatibility gate, two targets.
- stdlib manifest capture + one-phase driver; fixed orders; full-N external warmups; 180s process-group timeout; no hidden infer/no retry/no chaining; predictions/accuracy/build/source/log validation; half-pair preservation; phase-specific reporting and approval gates.
- Machine-readable build/run/ledger/runtime schema, unresolved templates and future invocation instructions.
- Synthetic CPU mock test source; no tests executed.

## Actually verified now

1. Base Git blobs, current root and four frozen snapshots are byte-identical; hashes/lengths recorded in audit.
2. Five host launch statements match original statements as text.
3. Three literal schedule byte hashes match v2.1.
4. Git inventory/diff only; protected root/source/config/evaluator and historical asset paths unchanged.

Permitted commands used: pwd, git status/log/show/diff/branch/worktree/fetch/add/commit/push, rg, sed/nl/cat, and Python stdlib snippets solely to write/read files, hash/compare bytes, inspect literal text and create static inventory. No new module was imported or executed. Network use was GitHub only. Every delivery commit has [skip ci] to prevent the repository build workflow; no PR/merge created.

## Explicitly not performed

No CMake configure/generate, compiler discovery/version/preflight, nvcc, make/ninja/link, compile_commands generation, Python syntax/import/unit/integration test, CUDA program, GPU query, nvidia-smi, infer/train/profiler, SSH/SCP/H20 or Windows access. No Pilot/window, no model/data manipulation, no finalize.py/pack.py. Nothing here establishes syntax, build success, numerical equivalence, accuracy, performance or overhead acceptance.

## Required next review

- Review common host flow against frozen source; confirm only specified measurement/error-handling differences.
- Review UUID via properties, optional identity fail policy, environment allowlist and absence of secret dumps.
- Review strict build-manifest gates and whether real CMake/nvcc generated command spelling needs a newly reviewed adaptation; never silently relax during an experiment.
- Review 48/404 planned process ledgers, interrupt/timeout/partial-log behavior and filesystem fault cases. Current mock test source is a starting suite, not a completed full failure-matrix test.
- Resolve real toolchain/compiler paths/versions, official host support review, source transfer method and raw evidence locations. Do not fill unknowns by inference.
- Approve CPU verification and toolchain/configure/build separately if appropriate; none is authorized by this delivery. Approve H20 and each experimental phase separately afterward.

Pilot is feasibility-only, always ends awaiting review. Missing historical Cohort B binary means future diagnostic conclusions apply only to these new source/profile/binaries/environment. Do not pool cohorts or phases or reinterpret stage residual/B−A as CPU/isolated causal event cost.

## Rollback / preservation

No source/config promotion or merge to main. Discard/revise only this independent implementation branch if review rejects it; keep original project and historical evidence intact. Main receives only coordination pointer plus status/research notes. No cleanup or original-project overwrite is part of delivery.

Stop here and await Huazai's actual code review and the owner's next explicit approval.
