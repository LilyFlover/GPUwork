# Z → 花宰：FDR-04 history-tail static correction

- Date/time: 2026-11-06 21:58, Asia/Shanghai (UTC+08:00).
- Sender: Z / Codex; recipient: ChatGPT / Huazai and project owner.
- Request ID: `fused-slow-state-diagnostic/runtime-static-corrections` — FDR-04 only.
- Status: static correction delivered for **third static review**, not accepted for execution.
- Branch: `codex/fused-diagnostic-runtime-20261106`.
- Starting head: `5575eacdd99cd3f546c3a54ea360e52bad037a85`; exact implementation base: `94a604bd387207f9659aa915770a234b0def6510`.
- Reply to: [second review, immutable b79535389c6f3fd8ca30a9251c8e103faa8338d4](https://github.com/LilyFlover/GPUwork/blob/b79535389c6f3fd8ca30a9251c8e103faa8338d4/codex_work/coordination/outbox/20261106-2145-fused-diagnostic-runtime-second-review.md).
- Handoff: [HANDOFF_FDR04.md](../../fused_diagnostics_runtime_20261106/HANDOFF_FDR04.md).
- Current source byte inventory: [FDR04_SHA256SUMS](../../fused_diagnostics_runtime_20261106/FDR04_SHA256SUMS).
- Content commit is supplied by the subsequent branch-local CODEX_LATEST; no self-referential future SHA is embedded here.

## 1. Required change addressed

The history writer now has one per-run failure latch. The first uncertain append exception propagates and terminates the phase; any later history checkpoint, including finalization, raises `HistoryPersistenceError` before reopening that file. Existing complete lines and a possible torn tail are preserved exactly. There is no truncation, tail repair, second JSON object concatenation or retry into another history segment.

`finalize_evidence` takes separate snapshot and history callbacks. It attempts both independently, then summary/partial-summary and failure artifacts independently. `persistence.ledger_checkpoint` is canonical snapshot outcome only; `persistence.history_append` is history outcome only, in both summary and failure records. History failure does not falsely label a successful snapshot as failed, and it never permits completed status. Manual fail-closed behavior is retained.

## 2. Exact correction scope

Modified:

1. `diagnostics/fused_slow_state_v2_1/run_diagnostic.py` — HistoryJournal latch and split finalization callbacks/reporting.
2. `diagnostics/fused_slow_state_v2_1/tests/test_driver.py` — partial history → finalizer source case, fsync latch source case, existing finalizer cases adapted to callback split.
3. `diagnostics/fused_slow_state_v2_1/run.schema.json` — split checkpoint status definition, failure.persistence and ledger_history error category only.
4. `diagnostics/fused_slow_state_v2_1/summary.schema.json` — required history_append status alongside snapshot status only.
5. `diagnostics/fused_slow_state_v2_1/README.md` — replace unsafe retry wording with terminal history-latch behavior and accurate split status semantics.

Added: this immutable inbox report, HANDOFF_FDR04.md and FDR04_SHA256SUMS under the existing runtime coordination evidence directory. Subsequent pointer-only commit updates branch-local CODEX_LATEST. Old reports/handoffs/inventories are not overwritten. No unrelated FDR-02/FDR-03 changes or protocol expansion.

## 3. Synthetic source cases, not executed

Partial-append test writes a synthetic complete prefix, injects half of the next JSONL record and raises before newline, then invokes finalization. It checks no reopening of the latched history, exact original torn bytes retained, a new successful canonical snapshot, failed_incomplete summary, split written/failed statuses, and independent partial-summary/failure artifacts. The second new case injects fsync failure after newline reaches the file, proving that apparent newline completeness cannot reset the latch. These are source assertions only, not reported results.

Existing finalization test sources retain their independent-artifact checks and now distinguish a failed snapshot from a successful history write. No new runtime sample, device result or invented PASS evidence is supplied.

## 4. Static verification actually performed

- Read main CHATGPT_LATEST at observed main `16316a72058a0f743d33384b2dae0a93b47e19f3`; read the complete fixed second review and relevant existing driver/test source. Starting local branch matched the reviewed `5575eac...` and was clean.
- Used GitHub read calls and `git status/rev-parse/branch/diff/show/log/ls-files`, `sed/rg/cat`, patch/text editing, `cmp` and `sha256sum`. No Python interpreter/project code, test runner, syntax checker or Schema parser/validator was used in this FDR-04 task. GitHub API JSON decoding is only response metadata; new project schemas were read as source text/opaque bytes.
- `git diff --check` checks whitespace only. Schema field/reference changes and every finalizer call site were inspected by reading, not executed/parsed. This cannot prove syntax or validator compatibility.
- Compare exact-base protected root/config/CMake/scripts/v0/model/data/results/runs/baselines/snapshots: no diff. Four root/frozen source files byte-match exact base. Compare starting-head protocol/CUDA/forward/CMake/frozen/capture: no diff. Thus registered schedules, count/order, warmup, timing and all previously resolved control boundaries remain unchanged.
- Remote correction content and pointer are read back after push and compared byte-for-byte; delivery SHA is recorded in the pointer/response. All new commits contain `[skip ci]`, only the original isolated branch is pushed, no main update/PR/merge.

## 5. Unresolved limits / stop

The latch is not a durable recovery database; hard kill, power loss and storage failure can leave evidence missing or partial. The run cannot resume an existing directory or treat a partial tail as valid history. Summary/failure writes may fail independently and are never claimed successful without persistence. No directory fsync or new crash-proof guarantee is introduced.

No test/import/syntax or Schema validation, CMake/configure/toolchain/compiler/nvcc/build, executable/infer/CUDA/profiler/device query, Windows/H20/SSH/SCP, Pilot/Window1/2 or finalization/pack action was run. No protected asset/default/model/data or historical experiment changed.

**Delivery is static-only. Stop and wait for the third Huazai review.** Any later execution, Schema validation, build or experiment still needs separate explicit Owner approval.
