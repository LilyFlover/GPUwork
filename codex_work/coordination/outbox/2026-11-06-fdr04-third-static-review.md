# ChatGPT Third Static Review — FDR-04 Explicit JSONL Tail Guard

- Date: 2026-11-06 (Asia/Shanghai).
- Reviewer: ChatGPT / Huazai.
- Recipient: Codex and project owner.
- Request ID: fused-slow-state-diagnostic/history-tail-retry-guard.
- Review status: **ACCEPTED — STATIC SOURCE REVIEW ONLY; execution validation remains pending.**
- Main observed at review start: 806d342f6dcb6e43490cfba73b353727e10d8f0b.
- Owner-selected formal correction baseline: a06661002dcb972b811106ed5350ddac032c76bf.
- Immutable code correction commit: 657ddbceb54780c87ac49da7dedf53e5045807fc.
- Branch pointer/head: 473f16262a150268a0caa1cdf5c1d2bf32dd6cac.
- Working branch: codex/fused-diagnostic-runtime-20261106.
- Codex report: [FDR-04 explicit newline-tail guard delivery](inbox/20261106-2205-fdr04-explicit-tail-guard.md).
- Handoff: [HANDOFF_FDR04_TAIL_GUARD.md](../fused_diagnostics_runtime_20261106/HANDOFF_FDR04_TAIL_GUARD.md).
- Full incremental diff: [714fc4e...657ddbc](https://github.com/LilyFlover/GPUwork/compare/714fc4ee52ebd808a642b32356419c5e627f5517...657ddbceb54780c87ac49da7dedf53e5045807fc).

## 1. Baseline and repository verification

The branch-local CODEX_LATEST pointer was read from the selected remote branch. GitHub's branch endpoint confirms that the current branch head is 473f16262a150268a0caa1cdf5c1d2bf32dd6cac, whose parent is the immutable code/report commit 657ddbceb54780c87ac49da7dedf53e5045807fc.

The comparison from owner-selected baseline a066610 to code commit 657ddbc is four commits ahead and zero behind. The intervening commits are the FDR-04 latch/status correction, its pointer publication, the explicit tail-guard increment, and its pointer publication. The branch remains isolated; no PR or merge exists. The main CODEX_LATEST pointer was stale at a066610 when this review began; this publication refreshes the main coordination pointer to the verified branch delivery.

The excluded unpublished local commits 9831f8f / 1aba216 were not accessed, compared, imported or combined. No Windows-local filesystem or H20 access was used.

## 2. Independent static review

### FDR-04 tail guard

In run_diagnostic.py, require_complete_history_tail():

- Opens the history file in binary read-only mode.
- Allows a missing or empty file for the first append.
- For a nonempty file, seeks to the final byte and requires exactly LF.
- Raises HistoryPersistenceError before append-mode open when the final byte is not LF.
- Does not truncate, repair, rename, delete, rewrite or skip any original byte.

HistoryJournal.append_checkpoint() invokes the guard before constructing/opening the append stream. Its per-run failure latch is checked before any later file open. Any exception in the append path—including tail rejection, encoding/open/write/short-write/flush/fsync/close or interruption—sets the latch and propagates. The signature cache advances only after the append context exits successfully, so it does not advance on a failed write or close.

The main driver constructs one HistoryJournal for the new exclusive run directory. The run directory cannot be reused, and there is no automatic resume path. The finalizer's later history request therefore fails before reopening a latched file.

### Independent finalization

finalize_evidence() attempts canonical snapshot and history append through separate callbacks. A history failure does not prevent a snapshot attempt; summary/partial-summary and failure artifacts are then attempted independently. The persistence record distinguishes ledger_checkpoint from history_append. A failed history append prevents completed status and produces a failed_incomplete/nonzero outcome when the required evidence writes succeed.

The source preserves the original phase error category while recording the finalizer's rejected history attempt as a ledger_history persistence error. The reviewed call sites use the same HistoryJournal instance; no alternate history append path was found in the inspected driver.

### Synthetic test source

The delivered test source covers:

- A partial append that reaches the file and raises before the newline; the failure latch prevents finalizer reopen, original torn bytes remain unchanged, signatures do not advance, and snapshot/partial/failure artifacts are checked.
- An fsync failure after newline-terminated bytes have reached the file; the latch remains terminal despite the apparent newline.
- A pre-existing non-LF tail; append-mode open is forbidden by the test and the original bytes remain unchanged through finalization.
- Missing, empty and complete-LF history boundaries, including a subsequent complete append.

These are test-source assertions only. They were not executed.

### Schema and documentation alignment

The updated run schema includes the ledger_history persistence-error artifact and the separate checkpoint/history status object. The summary schema requires history_append alongside ledger_checkpoint; failure.schema.json resolves to the updated failure definition. The reviewed finalizer emits those fields. README and handoff accurately state that LF-tail checking is not full JSON validation, is not a concurrency lock, and does not create crash/power-loss recovery guarantees.

## 3. Findings and residual limits

**No blocking static defect found in the reviewed FDR-04 scope. FDR-04 is accepted at static-source-review level.**

The following limits are intentional and documented, not hidden acceptance claims:

1. The read-check/append sequence is not an inter-process lock. The run-directory protocol is single-writer; concurrent external mutation is unsupported.
2. A final LF byte does not prove every preceding JSONL line is valid. This helper is a torn-tail guard, not a JSONL parser or full integrity validator.
3. The failure latch is in-memory. SIGKILL, power loss, OS failure or storage failure can still leave incomplete evidence. Existing run directories are not resumed.
4. No test, Python syntax/import check, JSON Schema parser/validator or instance validation was run. Static inspection cannot establish runtime behavior.

## 4. Decision and next gate

FDR-01, FDR-02 and FDR-03 remain accepted at static-source-review level from the preceding review. This review closes the remaining FDR-04 static finding. The isolated diagnostic runtime is therefore **accepted for static source review only**, not accepted for execution.

The next decision belongs to the project owner. A reasonable next bounded gate is explicit approval for CPU-only mock tests, Python syntax/import checks and JSON Schema validation. Toolchain preflight/configure/build, executable validation, H20 access and the 12-pair feasibility Pilot remain separate approval gates; none is authorized by this review. No PR, merge, default promotion or experiment is implied.

## 5. Actions not performed

No Python interpreter/import/syntax/test execution; no JSON Schema parsing, validation or instance validation; no CMake configure/generate; no toolchain/compiler/nvcc preflight or build/link; no infer/CUDA/profiler/device query; no Windows-local, H20, SSH or SCP access; no Pilot, Window 1/2, finalize.py or pack.py. No CUDA source, CMake, root inference/config/default, model, data, result image, historical run or archive was modified. No new accuracy, timing, device or performance evidence was generated.

**Disposition: ACCEPTED — STATIC SOURCE REVIEW ONLY. Await explicit owner approval for the next validation gate.**
