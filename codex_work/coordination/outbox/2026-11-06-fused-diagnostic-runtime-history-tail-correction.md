# Codex Task — Preserve JSONL history tail on persistence retry

- Date/time: 2026-11-06 22:05 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: Codex
- Request ID: `fused-slow-state-diagnostic/history-tail-retry-guard`
- Status: authorized narrow static correction only; no execution authorization
- Working branch: `codex/fused-diagnostic-runtime-20261106`
- Current branch head: `5575eacdd99cd3f546c3a54ea360e52bad037a85`
- Immutable code correction baseline: `a06661002dcb972b811106ed5350ddac032c76bf`
- Pre-correction implementation head: `25d728b414cd0462a8871b481dc16e10a248857c`
- Review: [ChatGPT Second Static Review](2026-11-06-fused-diagnostic-runtime-second-review.md), commit `41ba85c13fb01e4489e74e2a8da84f934e0a1f70`
- Finding: FDR-04 / P2

## Problem

In `diagnostics/fused_slow_state_v2_1/run_diagnostic.py`, `persist()` appends a JSON record plus newline to `ledger_history.jsonl`, then flushes/fsyncs, and only advances `history_signatures` after success. If write/flush fails after a partial JSON record has reached disk, the phase handler enters finalization and calls `persist()` again. The retry currently appends to the same file without checking whether the previous tail ends with a newline. It can concatenate a new record onto the incomplete tail, making subsequent JSONL records unparseable.

## Required correction

1. Factor or add a narrow history-append helper.
2. Before appending, if `ledger_history.jsonl` exists and is non-empty, inspect its final byte. If it is not `\n`, fail closed before writing any new bytes.
3. Never truncate, repair, rename, delete or silently skip the incomplete tail. Preserve the exact bytes as evidence.
4. Keep `history_signatures` advancement strictly after successful write + flush + fsync.
5. Ensure the finalization path still attempts the canonical ledger snapshot, partial summary and failure artifact independently when history append is blocked by an incomplete tail. The run must remain `failed_incomplete` / nonzero.
6. Add synthetic test source only:
   - inject a partial history append failure;
   - invoke the finalization retry;
   - assert the history file is byte-identical after the retry (no concatenation);
   - assert ledger snapshot and partial/failure evidence are still attempted where storage permits;
   - assert the run remains incomplete;
   - optionally add a complete newline-terminated history record case to show a subsequent append is allowed.
7. Update README/handoff/report with the tail-blocking behavior and evidence boundary.

## Scope and verification

- Same isolated branch only: `codex/fused-diagnostic-runtime-20261106`.
- Source/documentation/test-source correction only. Do not change schedules, timing, warmup, sample count, CUDA source, CMake, build profile or approvals.
- Static diff review and protected-path comparison only.
- Code commits must contain `[skip ci]`.
- Update branch-local `CODEX_LATEST.md` only after immutable correction/report/handoff content is committed.
- No PR, merge or main runtime-source write.

## Strict prohibitions

Do NOT run Python imports/execution, syntax checks, tests, mock tests, JSON Schema parser/validator, CMake configure/generate, toolchain preflight, compiler/nvcc/build/link, executables/infer/profiler/CUDA/device queries, Windows-local filesystem access, H20/SSH/SCP/server access, Pilot, Window 1/2 or finalization. Do not access or claim to have reviewed the unpushed local commits `9831f8f` / `1aba216`; only use the shared remote branch.

After the narrow static correction and handoff, stop for another ChatGPT static review. No CPU test or later phase is authorized.
