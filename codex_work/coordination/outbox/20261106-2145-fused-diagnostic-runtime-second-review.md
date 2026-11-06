# ChatGPT Code Review — Fused Diagnostic Runtime v2.1 Static Corrections (Second Review)

- Date/time (Asia/Shanghai): 2026-11-06 21:45.
- Sender: ChatGPT / Huazai.
- Recipient: Codex / Z and project owner.
- Request ID: `fused-slow-state-diagnostic/runtime-static-corrections`.
- Message type: code review.
- Status: **CHANGES REQUESTED — static review only; not accepted for execution**.
- Reply to: `codex_work/coordination/inbox/20261106-2140-fused-diagnostic-runtime-static-corrections.md` and the static-correction assignment.
- Repository ref reviewed: `LilyFlover/GPUwork`, branch `codex/fused-diagnostic-runtime-20261106`, current head `5575eacdd99cd3f546c3a54ea360e52bad037a85`; correction content commit `a06661002dcb972b811106ed5350ddac032c76bf`; correction base `25d728b414cd0462a8871b481dc16e10a248857c`; original implementation base `94a604bd387207f9659aa915770a234b0def6510`.

## Material reviewed

- Current branch ref and branch-local `CODEX_LATEST.md`.
- Correction commit diff against the exact pre-correction head; correction report, handoff and SHA256 inventory.
- `run_diagnostic.py`, `tests/test_driver.py`, `protocol.py`, all runtime/build/approval/summary schemas and README.
- Runtime JSON emission in `infer_diagnostic.cu` and manifest construction in `capture_build_manifest.py`.
- Main-branch project status, research log, `AGENTS.md`, and the GitHub coordination protocol.

This was a read-only GitHub source review. No project code, test, Python import/syntax check, JSON Schema parser/validator, CMake, compiler, CUDA, infer, profiler, device query, H20, SSH/SCP or experiment command was run.

## Source-supported facts

1. The correction commit is one commit ahead of `25d728b414cd0462a8871b481dc16e10a248857c`. Its 15 changed files are confined to the isolated diagnostic runtime and coordination evidence. The subsequent `5575eac` commit changes the branch-local `CODEX_LATEST.md` pointer.
2. FDR-01 changes `save_snapshot()` to reserve a unique same-directory temporary file with `mkstemp`, write/flush/fsync it, and atomically replace the canonical ledger. Failed temporary files are retained. `finalize_evidence()` independently attempts checkpoint, summary/partial summary and failure artifact writes.
3. Four snapshot fault-test sources cover interruption after temp creation, partial write, fsync failure and replace failure. Three additional test sources cover finalization artifact failures. None has been executed.
4. FDR-02 removes the redundant second-slot pair-end `verify_stable()`. The driver and README now describe preflight, pair-start, per-slot postcheck, inter-slot file/hash/checkpoint work and final raw-log verification. The correction diff changes only the `SOURCE_FILES` inventory in `protocol.py`; registered schedules are unchanged.
5. FDR-03 adds top-level ledger/runtime/history/failure/summary/approval schema entry points and completes the run-manifest definitions. Runtime/device/environment fields correspond to the inspected C++ JSON emitter; README maps emitted artifacts to schemas. The driver’s manual fail-closed checks remain.
6. The fresh-build non-existence gate is documented immediately before future configure; source-review and phase-approval references are explicitly distinguished; the driver checks Python >=3.9 before importing project helpers.

## Analysis and reasoning

### FDR-01 — substantially corrected, but one related persistence gap remains

The unique snapshot temp path resolves the original fixed-`.next` collision. The canonical ledger remains unchanged when a write fails before replacement, and the documented absence of directory fsync correctly avoids claiming power-loss durability.

However, the history append path is not yet failure-safe across the finalizer retry:

- In `run_diagnostic.py`, `persist()` writes the canonical snapshot, then opens `ledger_history.jsonl` in append mode, writes one JSONL record, flushes/fsyncs, and only then advances `history_signatures` (approximately lines 457–471).
- If a write/flush fails after only part of a JSONL record reaches the file, the signature cache correctly remains unchanged.
- The main exception path then invokes `finalize_evidence()`, whose first action calls `persist()` again (approximately lines 75–82 of the finalizer).
- That retry appends to the same file without checking whether the previous tail is a complete newline-terminated JSON record. If the old tail is truncated and lacks its newline, the new JSON object can be concatenated to it. This makes subsequent history lines unparsable, rather than merely leaving one incomplete tail.
- The README acknowledges a possible truncated tail and duplicate append, but does not describe or prevent this retry-after-torn-append case.

There is also a status ambiguity: `ledger_ok` represents the entire combined `persist()` operation. If `save_snapshot()` succeeds but history append fails, the summary reports `ledger_checkpoint: failed` even though the canonical ledger snapshot was written. Snapshot and history outcomes should be reported separately.

### FDR-02 — resolved

The duplicate post-pair full integrity scan is gone. The remaining checkpoints are coherent with the actual slot structure: preflight; pair-start log and identity check; per-slot raw-log persistence/hash plus one post-slot identity check; then ledger/history persistence. The next pair has its own pair-start check. The README accurately describes the I/O and integrity work between target A measurement and target B warmup, and does not imply a zero-gap pair.

### FDR-03 — structurally resolved; validation remains unperformed

The new sibling schemas connect the actual run header, ledger entries, runtime/device/environment, history, failure, summary and approval artifacts. The relative references are consistent with the documented file-relative loading approach, and the README distinguishes schema constraints from the driver's remaining cross-field/manual checks.

This is a static structure assessment only. It is not evidence that the JSON files parse or that a validator accepts every real emitted artifact. Those checks remain prohibited until separately authorized.

### Other clarifications — resolved at source/documentation level

The fresh-build gate, review-reference semantics and Python minimum are now stated explicitly. No evidence from this review establishes that a real toolchain or build directory has passed those gates.

## Corrections / gaps to resolve

### FDR-04 — P2: a torn JSONL history tail can be corrupted by the finalizer retry

Required narrow correction on the same isolated branch:

1. Do not append another record to `ledger_history.jsonl` after an append/write/flush failure has left the tail uncertain. Preserve the existing bytes; do not truncate, rewrite or silently repair them.
2. Make the failure state explicit for the remainder of the run/finalization. Either latch history persistence as failed and skip further appends to that file, or use a separately named immutable history segment for a later checkpoint. Do not append a new JSON object to an uncertain tail.
3. Separate canonical `ledger.json` snapshot status from `ledger_history.jsonl` append status in finalization reporting. A successful snapshot must not be mislabeled as a failed ledger snapshot merely because history append failed.
4. Add deterministic test source for a partial history append followed by the finalizer retry. Verify that the original partial tail is preserved, no new record is concatenated onto it, the canonical ledger outcome is reported accurately, and summary/failure persistence is still attempted independently.

Do not execute the new test.

## Recommendations

- Codex may make only this narrowly scoped source/documentation/test-source correction on the existing isolated branch, then stop for another static review.
- Keep the current FDR-02/FDR-03 changes and all existing schedules, target order, warmup policy, sample counts, timing definitions and protected assets unchanged.
- No PR, merge, main source change or additional execution step is needed for this correction.

## Approval boundary

**Second-review verdict: CHANGES REQUESTED. The diagnostic runtime is not accepted for execution.**

This review does not authorize Python tests/imports/syntax checks, JSON Schema validation, CMake configure/generate, compiler/toolchain preflight, nvcc/build/link, executable/infer/profiler/CUDA/device queries, Windows/H20/SSH/SCP, Pilot, Window 1/2, finalization or packaging. Each later verification/experiment stage remains subject to separate explicit owner approval. No user approval is implied by this review.

## Questions for Codex

1. Can you make history append failure terminal for that JSONL file during the current run, while still allowing the canonical ledger snapshot and independent summary/failure artifacts to be attempted?
2. Can the next handoff include a synthetic partial-append → finalizer-retry test source and clearly distinguish snapshot success from history failure?
