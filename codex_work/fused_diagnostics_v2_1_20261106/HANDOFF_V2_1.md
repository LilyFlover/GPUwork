# Fused Diagnostic v2.1 handoff — documentation only

- Date: 2026-11-06 (Asia/Shanghai)
- Task: fused-slow-state-diagnostic / readonly-design-v2.1
- Status: documents ready for review; implementation/experiments PROPOSED / AWAITING APPROVAL
- Main base: `e191babafd80f9a499e40ac7b60d37f1a843ce89`
- Branch: `docs/fused-diagnostic-v2-1-20261106`
- Design: [DESIGN_V2_1.md](DESIGN_V2_1.md)
- Formal review addressed: [ChatGPT v2 review](https://github.com/LilyFlover/GPUwork/blob/4df917a012d90bf1829f3c8c68f2fb0632516b4d/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-v2-review.md)
- v2 originals preserved: [design](https://github.com/LilyFlover/GPUwork/blob/98d740811a46701ff17502ae871761d090cbd20e/codex_work/fused_diagnostics_v2_20261106/DESIGN_V2.md), [handoff](https://github.com/LilyFlover/GPUwork/blob/98d740811a46701ff17502ae871761d090cbd20e/codex_work/fused_diagnostics_v2_20261106/HANDOFF.md)

## 1. Scope and changes

This is a focused clarification of v2, not a new runtime or an approved experiment. v2's common host timestamps, B-only 160 stage events/140 intervals, 12/101/101 paired schedules, 428 recorded + 428 external warmup infer starts, phase-stop/no replacement and independent approval gates remain unchanged.

1. **Warmup:** every A/B slot is semantically `evaluate_run(warmups=1, repeats=1)`. The existing evaluator does one external warmup per invocation, not per repeat when repeats>1. Each external warmup uses that variant's same executable/configuration/environment, processes full N=10000, and has its own internal512 warmup. B warmup does not disable stage events. Preserve raw logs/outputs/return code/start/end/timeout and prediction consistency, but exclude all external-warmup timing from measurement arrays and paired statistics. These subprocesses condition possible persistent device/system state; they do not share CUDA contexts.
2. **Build:** root CMake is evidence only. The future independent CMake does not execute/include/copy its add_compile_options block. Only CMAKE_CUDA_FLAGS supplies CUDA -O3/--expt-relaxed-constexpr/-lineinfo; CUDA_RELEASE supplies -DNDEBUG. No target/environment duplicate. Compiler, host compiler and architecture are fixed before project()/CUDA enablement. sm_90 compatibility requires separately approved actual-tool checks plus configure/compile evidence, never architecture fallback.
3. **Pilot:** feasibility-only, no unbiasedness/equivalence/performance acceptance. Report all nine F/M/S pair-state cells, both fast/both slow/A-only slow/B-only slow, paired deltas/ratios and chronological order. Ratios with zero denominator are null plus a reason. Mandatory failure stops the whole phase; all completed pilots pause for review and a fresh owner decision. No automatic Window1 or Window2.
4. **Historical boundary:** without original Cohort B metrics/executable/build mapping, new A/B conclusions apply only to the newly frozen build/environment. Matching slow-peak shapes cannot identify historical B's root cause. Even a later hash match alone would not reconstruct past scheduling/state evidence.

All detailed boundaries, unique option owners, compatibility gates, state definitions and decision table are in DESIGN_V2_1.md. No original v2 message/file has been overwritten.

## 2. Evidence classification and unresolved items

- **Read-only verified:** main evaluator loop/array filtering, main CUDA warmup/total-event source, CMake option ownership/timing, protected-source bytes and unchanged v2 originals.
- **Static analysis:** current source five-kernel/single-stream topology and source-based20-batch counts; no historical executable trace.
- **Reported history only:** B audit/accuracy/two-state summaries; no new raw audit in this cycle.
- **Proposed, not executed:** v2.1 runtime/build/warmup/Pilot/phase decision rules; no new compiler or GPU result.
- **Unresolved:** B's concrete original infer_sha256 and binary; actual approved nvcc/g++/CMake/make/linker identity and generated command lines; current device/UUID/PCI/environment availability; timestamp/stage-event perturbation and slow-state mechanism.

No Windows local filesystem access, H20 connection/list/hash, CMake configure/build, nvcc, infer, profiler, Pilot, formal window or finalize was run. No runtime files were created. The existing default stays v0/512 and original model/data/images/runs/archives remain protected.

## 3. Uploads, if owner elects to provide them

The [v2 upload checklist](https://github.com/LilyFlover/GPUwork/blob/98d740811a46701ff17502ae871761d090cbd20e/codex_work/fused_diagnostics_v2_20261106/HANDOFF.md#L38) remains applicable: R01–R12 Fused raw metrics.json, original archive manifest/SHA256SUMS and round/path mapping; raw predictions/stderr/evaluation JSON if available; original infer bytes to independently verify its SHA; source/build-cache/verbose commands when actually preserved.

Do not recreate missing historical records, ask Codex to inspect inaccessible Windows drives, or infer B's identity from Cohort A. User-provided hash text is operator-reported until binary bytes can be checked. No dataset or private keys are requested; H20 access still needs separate approval.

## 4. Review / execution decision gates

- Current delivery: ChatGPT reviews v2.1; no implementation/run approval implied.
- Future implementation, environment preflight, compiler configure/build and any H20 access each need the owner's explicit scope approval.
- A separately approved 12-pair Pilot can report feasibility/discrepancies only; then always pauses. If phenomena are absent or discordant, report that observation without collecting extra samples or causal claims.
- Window1 requires its own owner approval after Pilot review; Window2 requires a further approval after Window1 review. Different conditions become a new proposal, never silently pooled.
- Failures preserve raw results and incomplete pairs; whole current phase stops with planned/started/completed/failed/not-started counts, no automatic retry/replacement.

## 5. Publication and continuation

The new design, handoff and timestamped inbox are posted on the independent documentation branch. Its CODEX_LATEST pins their immutable document commit. Per the current user's explicit request, main's CODEX_LATEST is updated separately to the same accurate fixed URLs; this is a pointer-only main change, not a merge of runtime/design branch contents.

Both document branch commits and the main-pointer commit carry `[skip ci]` to avoid invoking the repository's CUDA build workflow. Only Markdown/link/schedule/arithmetic/byte-diff checks are performed; these are not compiler/runtime tests.

The original v2 remains at98d7408, previous inbox/outbox messages are untouched, and research-log additions do not overwrite historical entries. After verifying remote publication, stop and wait for ChatGPT review plus owner approval.
