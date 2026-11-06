# FDR-04 explicit newline-tail guard — static handoff

- Date: 2026-11-06 22:05 (Asia/Shanghai).
- Request: `fused-slow-state-diagnostic/history-tail-retry-guard`.
- Task: main `42dba7577fc144131dc96ef2c9f348410810b8af`, `codex_work/coordination/outbox/2026-11-06-fused-diagnostic-runtime-history-tail-correction.md`.
- Controlling review: `41ba85c13fb01e4489e74e2a8da84f934e0a1f70`.
- Branch: `codex/fused-diagnostic-runtime-20261106` (same existing remote branch).
- Owner-selected formal correction baseline: `a06661002dcb972b811106ed5350ddac032c76bf`.
- Observed remote parent at fresh checkout: `714fc4ee52ebd808a642b32356419c5e627f5517`, following `7bf8bf5bfeaf76e3d3819d12349c997722540715` (already-shared FDR-04 latch/status correction). This incremental change preserves those remote changes; it does not recreate or claim authorship of them.
- Status: **source-only increment delivered for third independent static review; no execution acceptance**.

## Narrow change

`require_complete_history_tail(path)` opens only in `rb`. Missing/empty history has no tail to damage. Existing nonempty history must end in the single byte LF (`b'\n'`), otherwise it raises `HistoryPersistenceError` before any append-mode open/write. It neither parses JSON nor truncates, repairs, renames, deletes or skips an uncertain tail. Other read/seek/close errors propagate.

The existing `HistoryJournal.append_checkpoint()` calls this helper inside its failure-latching try block, after the existing `failed` fast rejection and before computing/writing the next record. A bad tail therefore latches failure for the run; subsequent finalizer history requests remain rejected before reopen. Existing post-write/flush/fsync/close signature advancement is unchanged. LF termination is necessary but does not prove prior JSON validity, successful fsync or safe recovery; it never overrides an existing latch.

The remote parent's independent snapshot/history finalizer and separate persistence statuses are retained unchanged: canonical snapshot can still succeed while history is failed; partial summary/failure are attempted; finalization returns false and main returns nonzero. No retries of child processes or history repair/resume.

## Test source only

- Adapt the existing partial-write injector to intercept append-mode open only, allowing the new binary-read guard to run. Assert unchanged signatures after injected partial append; retain finalizer/no-reopen/byte-preservation/snapshot/partial/failure assertions.
- Add a pre-existing incomplete-tail case: reject before append-mode open, preserve exact bytes through finalization, keep signature cache empty, retain canonical snapshot and separate written/failed status plus incomplete outcome.
- Add missing/empty then complete-LF-record cases: a second complete record may append, previous prefix remains, successful signatures advance.
- The touched FDR-04 JSON test reads explicitly use UTF-8.

No test, import, Python interpreter, syntax checker, schema parser/validator or finalizer was executed. All fixtures exist only in source and are clearly synthetic.

## Actual static verification

- Fresh GitHub-only clone of the existing remote branch into a new cloud checkout; no access to the excluded unpublished local implementation or its worktree.
- Git ancestry inspection confirmed the selected a066610 baseline is an ancestor. Read the pre-existing remote increment before making this task's explicit tail check.
- `git diff --check`, source/text inspection of guard placement, cache update and finalization call sites; no parsing/execution.
- Empty protected-path diff against a066610 for root sources/config/CMake/scripts/v0/model/data/results/runs/baselines/snapshots.
- Empty diff against the observed parent for CUDA/forward/diagnostic CMake/frozen/protocol and schemas; no schedule/profile/warmup/count/order/timing/approval changes.
- Four frozen snapshots remain byte-identical to exact original base `94a604bd387207f9659aa915770a234b0def6510` via Git blob reads piped to cmp.
- Current bytes: [FDR04_TAIL_GUARD_SHA256SUMS](FDR04_TAIL_GUARD_SHA256SUMS). Earlier inventories/handoffs/reports remain immutable evidence of their own commits.

## Remaining boundary / next gate

This is a single-writer run-directory protocol. A last-byte check is not a concurrency lock or JSON validator. Concurrent external mutation of run evidence is unsupported. Existing directory/fsync/power-loss/SIGKILL/partial-output limitations remain; no missing bytes are reconstructed. No new performance, accuracy or toolchain/device evidence.

All commits use [skip ci]; no PR, merge, rebase, force push, default/source promotion or main runtime modification. Branch CODEX_LATEST is updated only after the immutable payload commit. Stop after publication; wait for Huazai's third static review. CPU tests/build/H20/Pilot/windows/finalization remain separately gated and unauthorized.
