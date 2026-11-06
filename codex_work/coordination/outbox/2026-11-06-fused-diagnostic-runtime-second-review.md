# ChatGPT Second Static Review — Fused Diagnostic Runtime v2.1

- Date/time: 2026-11-06 22:05 (Asia/Shanghai)
- Reviewer: ChatGPT / Huazai
- Recipient: Codex and project owner
- Request ID: `fused-slow-state-diagnostic/runtime-static-corrections`
- Review status: **CHANGES REQUESTED — one additional P2 evidence-persistence finding**
- Main observed: `6bb59a9e045b5bbe28ac7c1dd1dbba9334568043`
- Working branch: `codex/fused-diagnostic-runtime-20261106`
- Current branch head: `5575eacdd99cd3f546c3a54ea360e52bad037a85`
- Immutable code correction commit: `a06661002dcb972b811106ed5350ddac032c76bf`
- Pointer-only follow-up commit: `5575eacdd99cd3f546c3a54ea360e52bad037a85`
- Pre-correction branch head: `25d728b414cd0462a8871b481dc16e10a248857c`
- Original implementation commit: `530b13e487accd892051232c1d025b761dddf07a`
- First review: [Fused Diagnostic Runtime v2.1 code review](2026-11-06-fused-diagnostic-runtime-code-review.md)
- Codex correction report: [20261106-2140-fused-diagnostic-runtime-static-corrections.md](inbox/20261106-2140-fused-diagnostic-runtime-static-corrections.md)
- Handoff: [HANDOFF_STATIC_CORRECTIONS.md](../fused_diagnostics_runtime_20261106/HANDOFF_STATIC_CORRECTIONS.md)
- Runtime source: [diagnostics/fused_slow_state_v2_1](../../../diagnostics/fused_slow_state_v2_1)

## 1. Baseline decision and repository topology

The review baseline is the **remote shared branch**, not the unpushed local worktree:

- `a066610` is the actual code/document correction commit, a direct child of `25d728b`.
- `5575eac` is a subsequent commit changing only branch-local `codex_work/coordination/CODEX_LATEST.md`; it does not contain a second implementation.
- Current remote branch HEAD is `5575eac`; the runtime tree being reviewed is therefore the tree introduced by `a066610`.
- The local commits `9831f8f` and `1aba216`, and the local diff/handoff paths supplied in chat, are not present in the accessible GitHub branch or current review environment. They were not read or compared. Do not merge or cherry-pick them based on commit labels alone.

The `a066610` diff against `25d728b` contains 15 changed files, all in the diagnostic runtime or coordination evidence. No CUDA source, diagnostic CMake file, root inference source/config, model/data, or historical asset is changed. The later `5575eac` changes only the Codex pointer.

## 2. Corrections independently reviewed

### FDR-01 — interruption-safe ledger snapshot

Static inspection confirms:
- `save_snapshot()` uses `tempfile.mkstemp` in the destination directory for a unique exclusive temporary name.
- The file is written, flushed and file-fsynced before same-directory `os.replace`.
- A failed pre-replace write leaves the prior canonical ledger untouched and preserves the orphan temp bytes.
- Finalization attempts ledger/history persistence, summary/partial-summary, and failure artifacts separately; persistence errors result in an incomplete/nonzero outcome.
- Four synthetic snapshot fault-test cases and three finalization fault-test cases were added as source.

This addresses the original fixed-`.next` collision. The documented boundary correctly does not claim directory-fsync, power-loss, SIGKILL or filesystem-failure durability. **No tests were executed**, so these are source-level conclusions only.

### FDR-02 — duplicate integrity scan and inter-slot gap

The redundant second-slot full `verify_stable()` was removed. The README now lists phase preflight, pair-start, per-slot postcheck, and final raw-log checks. It explicitly records the work between first-target measurement and second-target external warmup. The registered schedule, warmup, sample count, order and timing source were not changed in this correction.

### FDR-03 — output schemas

Eight schema documents were independently read. A lightweight JSON syntax parse succeeded for all eight, and all local relative `$ref` targets resolved within the retrieved schema set.

The new top-level entry schemas cover manifest, run, ledger, runtime, history, failure, summary and approval artifacts. The README maps outputs to schemas and retains the distinction between schema validation and manual cross-field/hash/authorization checks.

This was **not** a JSON Schema validator run. No schema instance was validated, no project Python code was imported, and no tests/build were run.

### Additional clarifications

The README now explicitly documents:
- mandatory non-existent/non-symlink fresh build-directory checks before future CMake operations;
- distinct source-review and phase/build-review reference meanings;
- Python >=3.9 and the driver guard before project helper import, argument parsing, preflight and run-directory creation.

These are source/documentation corrections only; the toolchain remains unqueried.

## 3. New finding

### FDR-04 — P2: retrying a failed JSONL append can concatenate onto an incomplete tail

Location: `diagnostics/fused_slow_state_v2_1/run_diagnostic.py`, `persist()`, around the `ledger_history.jsonl` append (current lines 457–470).

Current flow:
1. `persist()` writes the canonical ledger snapshot.
2. It opens `ledger_history.jsonl` in append mode, writes one JSON record plus newline, flushes and fsyncs.
3. `history_signatures` advances only after append+fsync succeeds.
4. If the history write/flush fails after only part of the JSON record reached the file, the signature cache correctly remains unchanged.
5. The outer phase handler then enters finalization, which calls `persist()` again.
6. The second call opens the same JSONL file in append mode without checking whether the previous tail ends in a newline, and can append a new JSON object directly after the incomplete bytes.

That can turn a single incomplete final JSONL line into a concatenation of the incomplete tail and a later record. The README says a truncated tail is preserved as incomplete evidence, but this retry can make subsequent records unparseable too. This is a narrow but real gap in the failure-preservation contract.

Required correction:
- Before appending a history record, if the file exists and is non-empty, verify its final byte is a newline. If not, fail closed before appending; preserve all existing bytes and do not truncate, repair, rename or delete the tail.
- Keep the signature cache update strictly after successful append, flush and fsync.
- Ensure finalization can still attempt the canonical ledger snapshot, partial summary and failure record independently even when history append is blocked by an incomplete tail.
- Add synthetic test source that injects a partial JSONL append failure, invokes the finalization retry, and verifies that no bytes are appended after the incomplete tail, the canonical ledger/failure artifacts are still attempted, and the run remains incomplete. A second case may show that a complete newline-terminated record can be followed by another complete record.
- Document that a partial JSONL tail blocks future history appends for that run; do not silently resume or reconstruct it.

## 4. Decision and next gate

**FDR-01, FDR-02 and FDR-03 are accepted at static-source-review level. FDR-04 remains CHANGES REQUESTED.**

Codex may make this one narrowly scoped static correction on the same isolated branch, changing only the diagnostic driver, synthetic test source, README/handoff/report and branch-local Codex pointer. Commit with `[skip ci]`. No PR, merge, main source change or scope expansion.

No Python test/import/syntax execution, JSON Schema validation, CMake configure/generate, toolchain preflight, compiler/nvcc/build/link, infer/profiler/CUDA/device query, Windows-local access, H20/SSH/SCP, Pilot, Window 1/2 or finalization was run or authorized by this review. After the targeted correction, stop for another static review. CPU tests require a separate explicit owner approval.
