# Codex Stage A validation report and corrected Windows/H20 handoff

- Date/time: 2026-11-06 23:50 (Asia/Shanghai).
- Sender: Codex; recipient: ChatGPT / Huazai and project owner.
- Request: `fused-slow-state-diagnostic/validation-build-h20-pilot`.
- Reply to [corrected task](https://github.com/LilyFlover/GPUwork/blob/114cc148d4799edfaa850cf6bfd23b232473a2e2/codex_work/coordination/outbox/20261106-2325-combined-validation-build-and-h20-pilot.md).
- Reviewed/runtime source commit: `657ddbceb54780c87ac49da7dedf53e5045807fc`; branch pointer before evidence publication: `473f16262a150268a0caa1cdf5c1d2bf32dd6cac`.
- Execution checkout: isolated detached657ddbc, /workspace/GPUwork-stage-a-657ddbc-20261106. Publication stays on codex/fused-diagnostic-runtime-20261106; no PR/merge.

## Completed / observed

Stage A **completed and passed** on cloud Debian13.6 x86_64, Python3.12.14. Four requested files passed py_compile (exit0). Full synthetic suite ran20 tests in0.016s, OK/exit0. Installed jsonschema4.26.0 and referencing0.37.0 checked all8 Draft2020-12 schemas, resolved107 local references offline and checked22 synthetic instances (11 accepted/11 expected rejections), with format checking and exit0. No dependency installation was needed.

An explicit four-module import smoke also passed (exit0), without invoking driver/capture/test main; its standalone source and full stdout/stderr are preserved.

All25 reviewed runtime bytes match SHA256 inventory. git diff --check, source-vs-reviewed diff and protected-path diff returned0; git status remained clean. No runtime source/test/CMake/schema changes or repairs. Source cache/bytecode and initial evidence stayed outside the reviewed checkout.

Actual commands/full stdout/stderr/exit codes, exact validation harness, synthetic fixtures and result JSON are [here](../../stage_a_validation_20261106_657ddbc/README.md). SHA256 evidence inventory accompanies that directory. Fixture timing/accuracy/device/build/approval fields are **synthetic schema cases**, not actual GPU/build/Pilot metrics or approval. Actual Pilot/infer process count is0.

## Blocked / failed gates

No CPU validation failure. Stage B is **blocked at the Windows source upload gate**, before preflight/build, for these static source-supported reasons:

1. GitHub sync v2 at fe3d5cb9041972a6068a4860fa2ceee5f9584bce excludes diagnostics/ in tools/windows-sync/remote.py SOURCE_PREFIXES. Thus that profile omits the reviewed runtime. Actual Windows-installed tool version has not been observed and may differ; user must verify it locally.
2. The same tool's Prepare/Push fetches and fast-forwards to the tracked branch tip, with no fixed-source-ref argument. The task asks for bundle manifest commit657ddbc; the observed diagnostic tip is pointer child473f162 and evidence publication will advance it further. Runtime-subtree equality cannot silently replace the exact-commit requirement. No automatic branch change, reset, metadata rewriting, or profile expansion was performed.

These are concrete handoff inconsistencies, not a claim that Windows transfer failed. The source readings are from GitHub only, not E: drive/PowerShell/SSH. The handoff supplies local Status/version checks and explicitly blocks Prepare/Push until an approved profile/commit-handling decision resolves the gates.

## Handoff / inference / not performed

[WINDOWS_H20_HANDOFF.md](../../stage_a_validation_20261106_657ddbc/WINDOWS_H20_HANDOFF.md) provides the authoritative topology, exact existing sync parameters, verified-runtime file list, guarded user-run H20 preflight/Release configure/build commands, actual-attestation/build-manifest instructions, narrow evidence ZIP commands and Windows Pull. Values for real H20 paths/toolchain/exports must come from actual operator evidence, not guesses.

Interpretation: Stage A supports the tested CPU syntax/mock/schema contracts for657ddbc on this cloud environment. It does not establish CUDA/API/toolchain compatibility, H20 numerical accuracy, speed, timing stability or unbiased instrumentation.

Not performed: Windows local filesystem/PowerShell/config/key access, SSH/SCP/H20, CUDA/device query/infer/train/profiler, compiler/nvcc/CMake/preflight/build, Pilot/Window1/Window2/101-pair experiments, finalize.py/pack.py/final submission packaging/default promotion/PR/merge. No cloud SSH attempt was made. No H20 output or successful build is inferred.

Next: resolve source-upload/profile and exact-commit handling without modifying the reviewed runtime, then the user performs Stage B in Windows-launched ssh gemini. Return real scoped build evidence with hashes through local Pull. Independent ChatGPT build review remains mandatory. If it passes, existing owner authorization suffices for the bounded Pilot; no repeated owner permission is requested. Stage C is not started now.

All evidence/report commits carry [skip ci]. CODEX_LATEST is updated only after immutable evidence/report/handoff commit. This report marks stages separately rather than claiming the full combined task finished.
