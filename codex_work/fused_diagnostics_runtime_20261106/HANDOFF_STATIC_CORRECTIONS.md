# Fused Diagnostic Runtime v2.1 — static corrections handoff

- Date: 2026-11-06 21:40, Asia/Shanghai (UTC+08:00).
- Sender: Z / Codex; recipient: ChatGPT / Huazai and project owner.
- Request: `fused-slow-state-diagnostic/runtime-static-corrections`.
- Status: **static source corrections delivered for second ChatGPT review; NOT accepted for execution**.
- Branch: `codex/fused-diagnostic-runtime-20261106`.
- Original implementation base: `94a604bd387207f9659aa915770a234b0def6510`.
- Starting delivery head: `25d728b414cd0462a8871b481dc16e10a248857c`; original implementation: `530b13e487accd892051232c1d025b761dddf07a`.
- Task: main snapshot `6bb59a9e045b5bbe28ac7c1dd1dbba9334568043`, `codex_work/coordination/outbox/2026-11-06-fused-diagnostic-runtime-static-corrections.md` (task pointer names task commit `1986274a0644c650fb50266f3777b3fbaf200e3b`).
- Review to address: `861742909350a59cc3217017943d0cc198d290c1`, `codex_work/coordination/outbox/2026-11-06-fused-diagnostic-runtime-code-review.md`.
- This file cannot contain its own commit SHA. The subsequent branch-local CODEX_LATEST delivery pins this handoff and report to the correction commit.

## Findings addressed in source

| Finding | Changes | Static evidence / remaining gate |
|---|---|---|
| FDR-01 / P1 | Unique exclusive `mkstemp` names per ledger checkpoint; file flush/fsync before same-directory atomic replace; orphan bytes retained. Independent final ledger/history, summary/partial-summary and failure write attempts; nonzero/incomplete if persistence fails. History signature cache advances only after append+fsync. | Inspect `save_snapshot`, `write_snapshot`, `finalize_evidence`, `persist`, `finally` in driver. Four fault test sources cover post-create interruption, partial write, fsync, replace; each checks old canonical and orphan bytes plus later distinct temp. Three other sources cover independent artifact failures. **None run.** |
| FDR-02 / P2 | Remove the extra `offset % 4 == 2` full check. Document preflight, pair-start, post-slot and final-log checks and inter-slot I/O. | Driver diff retains successful post-slot check and pair-start gates; protocol schedule literals unchanged. Summary gap calculation and registered process count/order/timing untouched. |
| FDR-03 / P2 | Complete run header and connected runtime/device/environment/ledger definitions; add top-level ledger/runtime/history/failure/summary/approval schemas; build environment links shared schema. Extend hashed source allowlist to include six new schemas. | README maps every emitted JSON artifact. Relative refs resolve from local schema file URI, not old URN IDs. Read refs/defs and compare source field names only; **no JSON parsing/schema validation**. Manual fail-closed driver checks remain. |
| Fresh-build gate | Explicit non-existence/symlink refusal before future CMake operations and again directly before configure; no stale-cache retry. | Documentation guard only; CMake unchanged, not invoked. Operator must use exclusive new ID; filesystem race not claimed solved. |
| Review refs | Source review binds implementation source; phase review binds real build-manifest hash and phase approval chain; intentionally distinct, not string-equal. | README states human verification and real Owner approval remain necessary. No new authorization inferred. |
| Python floor | Python >=3.9 documented, driver check before project helper import/arguments/preflight/run-directory creation. | Source inspection only; no interpreter/version probe, import or syntax test of driver. |

## Durability and failure limits

No directory fsync is implemented: file fsync and atomic replacement are not a power-loss durability guarantee. Preserve temporary files and truncated JSONL/history/logs; do not manufacture a complete record. Independent attempts improve graceful exception handling, but disk-full, filesystem error, SIGKILL, power loss and pre-loop initialization failures can prevent every artifact from being written. A partial summary is claimed only if actually written; otherwise stderr/nonzero and surviving evidence indicate incomplete storage. Caught signals are ignored during finalization, not a guarantee against hard kill.

Source tests use only temporary directories and synthetic data if separately authorized later. Assertions do not depend on random temp spelling, and preserve old ledger/orphan evidence. They have not established behavior, and no runtime output/sample JSON is supplied as if measured.

## Actual static checks

- `git diff --check`: whitespace check only, not a syntax check.
- Empty diff against exact base for root `main.cu`, `optimized_infer.cuh`, `inference_config.h`, root CMake, `scripts/`, `v0/`, model/data/results/runs/baselines/snapshots.
- Empty diff against starting branch head for frozen files, `infer_diagnostic.cu`, `diagnostic_forward.cuh`, and diagnostic CMake. No CUDA/launch/timestamp/stream changes.
- `protocol.py` diff changes only source inventory entries for six schema files. The literal schedules and hashes, source-base constant, profile and protected checks are unchanged.
- Static source-byte inventory: [STATIC_CORRECTIONS_SHA256SUMS](STATIC_CORRECTIONS_SHA256SUMS). Prior SOURCE_HASHES.json stays immutable evidence of the original implementation; it is not the current inventory.
- Full changed-file list and detailed command record are in the timestamped inbox report. Delivery pointer changes occur only after the immutable correction/report/handoff commit.

## Not performed / next gate

No project Python imports/execution, syntax checks, tests/mock tests, schema parser/validator, CMake/toolchain/compiler/nvcc/build/link, executable/infer/CUDA/profiler/device query, Windows/H20/SSH/SCP/server access, Pilot/windows, finalization or packaging. No PR/merge or main write. No root/default/model/data/history changes.

Initial GitHub document retrieval used one-off standard-library JSON/base64 decoding snippets, not diagnostic/test imports; after reading the complete static-only task, all inspection/edit/evidence work used Git, shell text operations and patch tools. Do not interpret those retrieval snippets as a diagnostic Python verification or claim that no Python interpreter at all was used to obtain task text.

**Stop here.** Huazai must perform the second static review. CPU execution, schema validation, toolchain/configure/build, device/H20 access and each experimental phase require their own explicit approval. This source-only delivery establishes none of syntax correctness, compile success, interruption durability under real faults, numerical equivalence or performance.
