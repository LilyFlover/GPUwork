# Codex implementation delivery — isolated Fused Diagnostic Runtime v2.1

- Date/time: 2026-11-06 19:47 +08:00 (Asia/Shanghai).
- Sender: Codex. Recipient: ChatGPT / Huazai and project owner.
- Request ID: `fused-slow-state-diagnostic/runtime-implementation`.
- Type: implementation + static review handoff, **not an experiment report**.
- Status: delivered for code review; configure/build/test/program/H20/Pilot remain unauthorized.
- Branch: `codex/fused-diagnostic-runtime-20261106`.
- Exact source base: `94a604bd387207f9659aa915770a234b0def6510`.
- Reply to: [assignment](https://github.com/LilyFlover/GPUwork/blob/4f0cd951a8e8782556ad29790c61843a1d6b6a1e/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-runtime-implementation.md).
- Design: [v2.1](https://github.com/LilyFlover/GPUwork/blob/0b042d12af74dad338d1a577e0d46908f0db4c1a/codex_work/fused_diagnostics_v2_1_20261106/DESIGN_V2_1.md).
- Review: [ChatGPT v2.1](https://github.com/LilyFlover/GPUwork/blob/4a3d8afe8e56dd3f15544be92acc0aa7739151c1/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-v2-1-review.md).

## Delivery

- [Runtime implementation and future command contract](../../../diagnostics/fused_slow_state_v2_1/README.md)
- [HANDOFF_IMPLEMENTATION.md](../../fused_diagnostics_runtime_20261106/HANDOFF_IMPLEMENTATION.md)
- [SOURCE_EQUIVALENCE_AUDIT.md](../../fused_diagnostics_runtime_20261106/SOURCE_EQUIVALENCE_AUDIT.md)
- [Static SHA256 inventory](../../fused_diagnostics_runtime_20261106/SOURCE_HASHES.json)

The commit containing this immutable report contains the implementation/audit/handoff. CODEX_LATEST is updated subsequently with that exact SHA, avoiding self-referential hashes. Main receives only a pointer plus project-status/research notes; no code merge or PR.

## Implemented source behavior — not runtime-verified

Shared A/B TU, frozen original FP32 kernels, same five launch statements. Fixed fused/512/N10000, one stream, same pinned/device buffers and inner512 warmup;20 batches/272 tail. No optimization/new kernel/graph/extra stream.

Both have identical steady_clock enqueue/wait boundaries and original total CUDA events. B-only160 events before warmup,140 raw intervals; signed residual, explicit alias equality. No per-stage sync/poll/I-O. Metadata comes from actual infer ordinal/properties/runtime/driver API version, UUID via properties, optional PCI query status. No ordinal0 or driver package assumptions. Environment allowlist redacts paths and rejects unusual values.

Independent CMake requires compiler/host/arch before project, new Release profile and unique flag sources. Future configure checks12.6.x and exact compute_90/sm_90; not invoked. Stdlib manifest capture + one-phase driver implement identity checks, full-N external warmup, fixed schedules, own-process-group timeout, no retry/chaining, raw/half-pair logs, complete F/M/S table and paired/statistical reporting. Schemas/unresolved null templates/future commands and synthetic CPU mock test source are supplied.

## Verified static evidence

Four snapshots equal exact base blobs and protected root bytes; SHA256/lengths recorded. Five launches match original source text. Literal CSV hashes match v2.1 with12/101/101 pairs. Protected root/source/config/evaluator/model/data/image/run/snapshot paths have no Git diff. New inventory has source/docs/templates/tests only, no model/data/build/run/device values.

This is not syntax, compile, link, API compatibility, numerical accuracy, performance or instrumentation-unbiasedness validation. 98.94% is historical evidence and a future driver check, not a new measurement. Historical Cohort B binary remains unavailable/unverified; future conclusions are new-build-only.

## Operations actually used and not used

Used: `pwd`, `git status --short`, `git log`, `git show <ref>:<path>`, `git diff`, `git remote -v`, `rg`, `sed`, `nl`, `cat`; Git fetch/worktree/branch operations for isolation; quoted heredoc writes; `python3 -B -` snippets only for file writing/reading, byte equality, SHA256, static literal comparison and inventory JSON. Git add/commit/push publishes source/docs with `[skip ci]`; no PR/merge. No new module or test imported/executed. Network use limited to GitHub.

Not run: CMake configure/generate, compiler/version/preflight, nvcc/make/ninja/link, Python syntax/import/CPU mock/integration tests, CTest/CUDA tests, infer/train/profiler/nvidia-smi/device program, SSH/SCP/H20 or Windows filesystem access, Pilot/windows, finalize.py/pack.py. No build/run directories created. All commits contain `[skip ci]` to avoid the repository's push-triggered CUDA build.

## Review requests / remaining risks

1. Review common five-launch specialization, original total-event placement/API, shared timestamps, B-only hooks, post-timing metadata/cleanup/formatting and documented host-only differences.
2. Review strict generated-command/manifest parser and optional identity/env policy before actual toolchain selection. Never silently relax gates during an experiment.
3. Review whole-phase stop and partial-log/ledger behavior. SIGKILL/power/storage failure can prevent buffered logs reaching disk; missing evidence is incomplete, never accepted or resumed. Supplied mock source is a starting suite, not completed full fault coverage.
4. Predeclared descriptive Pilot relative-difference threshold never authorizes acceptance or continuation. Pilot always pauses; Window1/2 require separate owner approvals.
5. No next execution scope is authorized by delivery. First actual code review, then an explicit owner decision on CPU tests/toolchain preflight/configure/build/H20/experiments.

**Stop after delivery; wait for Huazai code review and owner approval.**
