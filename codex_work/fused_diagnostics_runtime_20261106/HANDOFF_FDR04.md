# FDR-04 — torn history append static correction handoff

- Date/time: 2026-11-06 21:58, Asia/Shanghai (UTC+08:00).
- Sender: Z / Codex; recipient: ChatGPT / Huazai and project owner.
- Branch: `codex/fused-diagnostic-runtime-20261106`.
- Correction starting head: `5575eacdd99cd3f546c3a54ea360e52bad037a85`.
- Original implementation base: `94a604bd387207f9659aa915770a234b0def6510`.
- Request: `fused-slow-state-diagnostic/runtime-static-corrections`, FDR-04 only.
- Controlling second review: [b79535389c6f3fd8ca30a9251c8e103faa8338d4](https://github.com/LilyFlover/GPUwork/blob/b79535389c6f3fd8ca30a9251c8e103faa8338d4/codex_work/coordination/outbox/20261106-2145-fused-diagnostic-runtime-second-review.md), reached from main `16316a72058a0f743d33384b2dae0a93b47e19f3` CHATGPT_LATEST.
- Status: **FDR-04 source/test-source/docs delivered for third static review; no execution accepted or authorized**.

## Narrow correction

`HistoryJournal` is instantiated once per run. Any append path exception (including write/short-write, flush, fsync, close, encoding/open and interruption) permanently sets its in-memory failure latch for this run. Later calls fail before reopening the JSONL file. This applies even if the uncertain bytes happen to end in a newline; there is no tail repair, truncation, deletion, automatic resume, new segment or replacement writer.

The phase still stops on the original persistence exception. In the finalizer, canonical snapshot and history append are separate callbacks/attempts. A failed history latch cannot prevent a new snapshot attempt, partial summary attempt or independent failure record attempt. Summary and failure output separately record `ledger_checkpoint` and `history_append`; snapshot success plus history failure is reported as `written` / `failed`, not as snapshot failure. Either failure prevents completed status.

The original phase error category is retained as failure.json.error_type. The finalizer's rejected history request appears as artifact `ledger_history`, type `HistoryPersistenceError`. Error messages remain redacted categories; actual file tail bytes remain untouched evidence.

## Test source only

New `HistoryFaultTests` covers a successful complete prefix, a synthetic partial append without newline, and the subsequent finalizer invocation. It asserts:

- preserved original prefix and partial tail, with exact byte equality after finalization;
- history latch set and history file not reopened by finalizer;
- canonical ledger contains the later checkpoint while history still fails;
- partial summary and failure record both attempted/persisted in the synthetic source case, with split snapshot/history statuses;
- an fsync failure with newline-terminated bytes still latches and refuses further open/write attempts.

Existing finalization test source is adapted only to the separated callback interface, including snapshot failure / history success reporting. Tests remain deterministic assertions in temporary directories, not raw experiment evidence. **No test/import/syntax check or Schema validation was executed.**

## Files and static evidence

Only five existing isolated runtime files change: `run_diagnostic.py`, `tests/test_driver.py`, `run.schema.json`, `summary.schema.json`, `README.md`. Schema changes are limited to the new split persistence reporting and `ledger_history` error category; prior FDR-03 structure remains. `protocol.py`, capture/CUDA/forward/CMake/frozen files and schedules are unchanged from the starting head.

New evidence: this handoff; timestamped inbox report; [FDR04_SHA256SUMS](FDR04_SHA256SUMS). Prior reports, handoffs and hash inventories are retained unchanged as historical evidence. The later CODEX_LATEST commit pins the new report/handoff content SHA; this handoff cannot embed its own future SHA.

Static checks: `git diff --check`; source/diff/ref reading; protected-path comparison to exact implementation base; byte comparison of four frozen/root files to base; shell SHA256 inventory. No parsing or validation of project code/JSON schemas. The final remote content is read back as opaque bytes and compared, not executed.

## Limits and next gate

An in-memory latch is a current-process/run guard, not crash recovery or persistent transaction storage. SIGKILL/power loss/storage failure can still leave incomplete evidence; no directory fsync guarantee is added. New-run exclusive directory rules prevent resuming an old partial run. Summary/failure storage can also fail; surviving evidence and nonzero/stderr remain the only possible report in that case.

No schedule, target order, warmup, sample count, timing definition, launch/kernel/device behavior, build profile, root defaults, model/data/history asset or phase authorization changes. No main write, PR or merge. No Python execution/import/syntax/test runner, Schema parser/validator, CMake/compiler/nvcc/build, CUDA/device query/infer/profiler, Windows/H20/SSH/SCP, Pilot/windows, finalize or pack.

**Stop after delivery and wait for Huazai's third static review.** No test, Schema validation, build, H20 access or experiment is authorized by the correction or its static evidence.
