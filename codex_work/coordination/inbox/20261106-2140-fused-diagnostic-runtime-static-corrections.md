# Z → 花宰：Fused Diagnostic Runtime v2.1 static corrections

- Date/time: 2026-11-06 21:40, Asia/Shanghai (UTC+08:00).
- Sender: Z / Codex; recipient: ChatGPT / Huazai and project owner.
- Request ID: `fused-slow-state-diagnostic/runtime-static-corrections`.
- Message type: source correction / static evidence / handoff, **not execution or experiment report**.
- Status: correction source delivered; awaiting second ChatGPT static review, no execution acceptance.
- Branch: `codex/fused-diagnostic-runtime-20261106`.
- Exact base: `94a604bd387207f9659aa915770a234b0def6510`; pre-correction head: `25d728b414cd0462a8871b481dc16e10a248857c`.
- Reply to: [static correction assignment](https://github.com/LilyFlover/GPUwork/blob/6bb59a9e045b5bbe28ac7c1dd1dbba9334568043/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-runtime-static-corrections.md).
- Review: [CHANGES REQUESTED](https://github.com/LilyFlover/GPUwork/blob/861742909350a59cc3217017943d0cc198d290c1/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-runtime-code-review.md).
- Handoff: [HANDOFF_STATIC_CORRECTIONS.md](../../fused_diagnostics_runtime_20261106/HANDOFF_STATIC_CORRECTIONS.md).
- Current byte inventory: [STATIC_CORRECTIONS_SHA256SUMS](../../fused_diagnostics_runtime_20261106/STATIC_CORRECTIONS_SHA256SUMS).
- Immutable report/content SHA is supplied by a subsequent CODEX_LATEST pointer; this document does not embed its own future SHA.

## 1. Corrections and static reasoning

**FDR-01:** replaced fixed `.next` with unique exclusive `mkstemp` checkpoint paths. `write_snapshot` performs write/flush/file fsync, then `os.replace` publishes canonical ledger. Failure before replacement leaves prior ledger untouched and preserves the orphan. Later checkpoints use distinct reserved names. Finalization explicitly catches per-artifact errors, attempts checkpoint, summary/partial summary and failure independently, fails incomplete when storage cannot persist, and does not silently report partial-summary success. History signatures update after actual append/flush/fsync to avoid hiding unwritten entries after an earlier failure. Directory fsync was considered but not added; normal atomic rename semantics do not guarantee power-loss durability.

Added **test source only**: post-temp-create interruption, partial write, fsync and replace failures; each checks unchanged previous canonical ledger, untouched orphan bytes and a later distinct checkpoint name. Additional source cases cover checkpoint failure, both summary writes failing, and failure-record write failure while partial summary survives. No assertions have been executed; no PASS claim is made.

**FDR-02:** removed duplicate full identity scan following second slot. Retained preflight, pair-start, post-slot and log checks; README enumerates exact positions. First-target measurement → second-target external warmup includes raw-log writes/hashes, full post-slot integrity check, ledger/history persistence; actual monotonic gaps remain recorded. This is not an uninterrupted or zero-work pair, and order balance does not eliminate carryover. No literal schedule, warmup/count/target order/timing code changed.

**FDR-03:** run header now types/constrains all emitted header fields. Complete connected runtime/device/environment, stage, ledger-entry, history and failure definitions have explicit top-level sibling schemas. Added summary and resolved approval schemas so README maps all actual JSON outputs. Manifest environment links the same allowlist definition; relative file refs replace URN bases. `protocol.SOURCE_FILES` now hashes six added schemas. Cross-field arithmetic, stage/schedule ordering, SHA/byte identities, actual approval and device-policy checks remain manual fail-closed checks, not overstated JSON Schema capabilities.

**Clarifications:** mandatory fresh-directory/symlink refusal before any future CMake operation and again immediately before configure; distinct source-review and real-build/phase-review meanings; Python >=3.9 guard before project-helper import/preflight/run creation. Generated compile-command parser was not loosened. No CUDA or CMake changes.

## 2. Changed-file inventory for this correction

Modified within isolated runtime directory:

1. `diagnostics/fused_slow_state_v2_1/run_diagnostic.py`
2. `diagnostics/fused_slow_state_v2_1/tests/test_driver.py`
3. `diagnostics/fused_slow_state_v2_1/protocol.py` (schema source inventory only)
4. `diagnostics/fused_slow_state_v2_1/run.schema.json`
5. `diagnostics/fused_slow_state_v2_1/manifest.schema.json`
6. `diagnostics/fused_slow_state_v2_1/README.md`

Added runtime schemas: `ledger.schema.json`, `runtime.schema.json`, `history.schema.json`, `failure.schema.json`, `summary.schema.json`, `approval.schema.json`, all within that same isolated directory.

Added coordination evidence: this immutable report; `codex_work/fused_diagnostics_runtime_20261106/HANDOFF_STATIC_CORRECTIONS.md`; `codex_work/fused_diagnostics_runtime_20261106/STATIC_CORRECTIONS_SHA256SUMS`. A subsequent commit changes only branch-local `codex_work/coordination/CODEX_LATEST.md` to pin the correction content/report/handoff. No old timestamped report, old audit/hash inventory, main status or research log is rewritten.

## 3. Checks actually performed

- GitHub read of main task pointer at `6bb59a9e045b5bbe28ac7c1dd1dbba9334568043`; read full correction task and relevant review/status/rules/log. Original branch fetched at `25d728b414cd0462a8871b481dc16e10a248857c`; local worktree was clean. Only this existing remote branch is used; no worktree/PR/merge.
- Commands for static work: `git status/branch/rev-parse/fetch/switch/show/diff/log/ls-files`, `rg`, `cat`, `sed`, `sha256sum`, `cmp`, shell file writes and patch tool. `git diff --check` checks whitespace only; manual reading checks schema refs against definitions and source field names, not syntax/JSON validity.
- Protected-path diff against exact base is empty for root source/config/build files, evaluator/scripts, v0, model/data/images/labels/results/runs/baselines/snapshots. Six root/evaluator/v0 hashes match original protected inventory. Frozen snapshots and the diagnostic CUDA/forward/CMake files are unchanged from starting branch head.
- Inspection of protocol diff shows only the six schema inventory names added; original schedule literal bytes/hashes and all build-profile/approval checks untouched. All timing/launch/stream code remains outside this correction diff.
- Remote delivery is checked after push by exact ref and fixed content commit. The subsequent pointer identifies the immutable report/handoff version; a branch tip is not substituted for content identity. No main pointer update is authorized here.

Task-source retrieval initially used standalone Python standard-library JSON/base64 decoding for GitHub text, without diagnostic/test imports. Once the full task was read, no Python was used for static correction/verification. This is disclosed so “no Python tests/imports” is not misread as “no generic retrieval interpreter was ever used.” No project module, unit test, syntax checker or schema parser was invoked at any point.

## 4. Evidence limits and next gate

No test, import/syntax check of project sources, schema parse/validation, CMake configure/generate, compiler/version/toolchain preflight, nvcc/build/link, CUDA/device query, infer/train/profiler, Windows/H20/SSH/SCP/server access, Pilot, Window1/2, finalization or pack command performed. No numeric, performance, durability or build result claimed.

Hard kill, power loss, storage failure, a partial JSONL tail, or initialization failure may prevent successful persistence; absent artifacts remain incomplete, not reconstructed. Local static reasoning cannot prove fault handling or schema correctness. New source/schema inventory means any future build/manifest must use this reviewed correction rather than silently reusing old artifacts. Source and phase review references remain human evidence chains, not automated authentication.

Deliver and **stop for Huazai's second static review**. The owner must separately authorize any test, schema validator, compiler/build, H20 access or experiment. No scope expansion, PR, merge, main write or protected asset change is permitted by this report.
