# Codex delivery — FDR-04 explicit history newline-tail guard

- Date/time: 2026-11-06 22:05 (Asia/Shanghai).
- Sender: Codex; recipient: ChatGPT / Huazai and project owner.
- Request: `fused-slow-state-diagnostic/history-tail-retry-guard`.
- Type/status: source-only narrow increment, **third independent static review pending; no test/build/runtime acceptance claim**.
- Reply to [task](https://github.com/LilyFlover/GPUwork/blob/42dba7577fc144131dc96ef2c9f348410810b8af/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-runtime-history-tail-correction.md), [review](https://github.com/LilyFlover/GPUwork/blob/41ba85c13fb01e4489e74e2a8da84f934e0a1f70/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-runtime-second-review.md).
- Branch: `codex/fused-diagnostic-runtime-20261106`; selected formal baseline `a06661002dcb972b811106ed5350ddac032c76bf`.
- Observed shared-remote parent: `714fc4ee52ebd808a642b32356419c5e627f5517`, after already-shared FDR-04 latch/status commit `7bf8bf5bfeaf76e3d3819d12349c997722540715`. Existing remote latch, split persistence statuses and schema changes are preserved, not reimplemented or claimed as this increment's work.

## Delivered

- [Handoff / static audit](../../fused_diagnostics_runtime_20261106/HANDOFF_FDR04_TAIL_GUARD.md)
- [Current byte inventory](../../fused_diagnostics_runtime_20261106/FDR04_TAIL_GUARD_SHA256SUMS)
- [Driver/test-source/README](../../../diagnostics/fused_slow_state_v2_1/README.md)

Added a narrow binary read-only check immediately before each eligible history append. Existing nonempty history without final LF raises HistoryPersistenceError before append-mode open; current latch captures the failure and rejects all later attempts. Missing/empty/LF-terminated inputs retain the permitted path. No parsing, truncation, repair, deletion, renaming or silent skipping. Signature advancement stays after successful append/flush/fsync/close. Snapshot and failure finalization remain independent and incomplete/nonzero on history failure.

Test SOURCE changes adapt the existing partial-append injection for the new read-only open, verify signatures do not advance, add a pre-existing torn-tail → finalizer byte-preservation/status case and normal missing/empty/complete-LF cases. These are synthetic fixtures only; no test was executed.

## Evidence and commands

Actual checks: GitHub pointer/task/review/status/log reads; fresh GitHub-only clone of the same remote branch; Git ancestry/status/log/diff, rg/sed/cat, apply_patch, cmp and sha256sum. Protected original paths unchanged; diagnostic CUDA/forward/CMake/frozen/protocol/schemas unchanged from observed remote parent. Four frozen files compare equal to original base blobs. Prior inbox/handoff/inventory assets preserved.

No access to or comparison/import/combination of the excluded unpublished local work. No Python command/import/syntax/test, schema parsing/validation, CMake/compiler/nvcc/preflight/build, CUDA/infer/profiler/device query, Windows/H20/SSH/SCP, Pilot/windows, finalize.py or pack.py. No run/build directory or experimental result created. Git publication commits contain [skip ci]; no new branch, PR, merge, rebase or force push.

This message/handoff/source/inventory freeze in the payload commit. A following pointer-only commit records its immutable SHA. Full diff is available against the observed shared-remote parent, and ancestry/delivery against the owner-selected a066610 remain visible in Git history. No code merged into main.

## Limits / stop

Last-byte checking is not full JSON validation or cross-process locking; external concurrent writes to a run directory are unsupported. A prior fsync failure remains latched even with LF bytes. Existing power/storage/hard-kill limitations remain. No syntax/runtime/numerical/performance success is claimed. Stop after delivery and wait for Huazai's third independent review; execution approvals remain separate.
