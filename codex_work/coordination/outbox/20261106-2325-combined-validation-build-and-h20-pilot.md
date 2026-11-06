# Codex Execution Task — Combined CPU Validation, CUDA Build, then H20 Pilot

- Date/time: 2026-11-06 23:25 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: Codex / Z
- Request ID: `fused-slow-state-diagnostic/validation-build-h20-pilot`
- Type: bounded execution authorization and staged handoff
- Status: **OWNER-AUTHORIZED WITH GATES**
- Owner authorization: the user explicitly approved CPU validation and toolchain/build together, followed by an actual H20 experiment ("1、2一起吧……然后我们直接h20实际实验"). This authorizes the bounded 12-pair feasibility Pilot only after the validation/build gate and independent build-evidence review.
- Formal code source: `diagnostics/fused_slow_state_v2_1` at immutable commit `657ddbceb54780c87ac49da7dedf53e5045807fc`.
- Current isolated branch pointer: `codex/fused-diagnostic-runtime-20261106`, HEAD `473f16262a150268a0caa1cdf5c1d2bf32dd6cac`.
- Owner-selected correction baseline: `a06661002dcb972b811106ed5350ddac032c76bf`.
- Static source review: [third FDR-04 review](https://github.com/LilyFlover/GPUwork/blob/main/codex_work/coordination/outbox/2026-11-06-fdr04-third-static-review.md).
- Project state: main `5105da1a28ccbb9cf41e4f6c81e14c587eaa0b6e` at task preparation.

## 0. Non-negotiable scope

The user authorizes this sequence:

1. CPU-only validation (Python syntax/import, synthetic mock tests, JSON Schema validation).
2. CUDA toolchain preflight, isolated CMake configure and Release build.
3. After successful steps 1–2 and independent ChatGPT review of the actual build manifest/evidence, execute **Pilot only** on an actual NVIDIA H20.

This is not permission for Window 1, Window 2, 101-pair runs, final acceptance, `scripts/finalize.py`, `scripts/pack.py`, default promotion, code merge, or any change to root inference code/configuration, CUDA kernels, model, data, labels, results, historical runs or archives.

Do not modify diagnostic runtime source/tests/CMake/schemas as part of this task. If validation exposes a defect, stop and report it; request a separate correction task. No automatic repair.

Keep the code branch isolated. Do not create a PR, merge, rebase, force-push, cherry-pick unpublished local commits, or write runtime code to main. All task/evidence commits use `[skip ci]`.

## 1. Access and environment boundary

The user's H20/SSH/SCP authorization is explicit for the bounded Pilot. It does **not** make their Windows filesystem or local SSH configuration visible to Codex.

- Use only remote H20 access and credentials already provisioned inside the actual Codex execution environment.
- The historical SSH alias `gemini` is known to exist in the user's local environment; do not assume it exists in Codex cloud.
- Never read or request the user's Windows `~/.ssh`, local private keys, passwords, tokens, or credentials. Never put secrets in GitHub or logs.
- First determine whether this execution environment can actually reach the approved H20 host. If not, report the exact access limitation. Do not claim H20 access, build-on-H20, or a GPU run. Complete CPU-only checks if possible, then stop. Do not invent a route or ask for credentials in chat.
- Do not assume a GitHub checkout gives access to `/gemini`, local Windows files, or the H20 device.

## 2. Stage A — CPU validation

Use the exact reviewed source commit above in an isolated checkout. Record `git rev-parse HEAD`, `git status --short`, Python version and OS.

Requirements:

1. Python must be >=3.9. Run `py_compile` on all shipped Python source/test files: `protocol.py`, `run_diagnostic.py`, `capture_build_manifest.py`, and `tests/test_driver.py`.
2. Run the complete synthetic CPU test suite:
   `python3 -m unittest discover -s diagnostics/fused_slow_state_v2_1/tests -v`.
   Record exact test count, pass/fail, command, exit code and full output. Tests must remain synthetic and use their temporary directories. They must not invoke CUDA, infer, H20 or real experiment data.
3. Validate all eight Draft 2020-12 schemas: `manifest.schema.json`, `run.schema.json`, `ledger.schema.json`, `runtime.schema.json`, `history.schema.json`, `failure.schema.json`, `summary.schema.json`, `approval.schema.json`. Use a real JSON Schema validator (prefer preinstalled `jsonschema` 4.x): parse every schema, call `Draft202012Validator.check_schema`, resolve local file-relative references, and validate representative synthetic instances where appropriate. Do not equate `json.tool` parsing with Schema validation. The `*.example.json` templates are intentionally unresolved and should not be accepted as runtime approval/manifest instances.
4. If no suitable validator is preinstalled, use a disposable virtual environment and install only the required validator there if the configured package source is available; do not modify system Python. If dependency acquisition is unavailable, report Schema validation as blocked rather than claiming success.
5. Run `git diff --check` and verify that the source checkout remains unchanged.

If any syntax check, test, schema check/reference resolution, or protected-source check fails, stop before configure/build and report. Do not edit code to make tests pass.

## 3. Stage B — toolchain preflight, isolated configure and build

Perform this on the actual approved Linux/H20 host if Codex has provisioned access. Do not build on an unrelated cloud host and later imply that it was an H20 build. If H20 host access is unavailable, Stage B is blocked unless the user later authorizes a different build host.

1. Create a **new isolated source checkout/staging directory** pinned to `657ddbceb54780c87ac49da7dedf53e5045807fc`. Do not overwrite or modify `/gemini/code/gpu-hw1`, the user's working tree, or any historical archive. Use an unused staging path and verify it is absent before creation.
2. Run and preserve exact stdout/stderr/exit codes for:
   - `cmake --version` (must be >=3.22.1);
   - approved NVIDIA `nvcc --version` (must be CUDA 12.6.x);
   - approved host compiler `--version`;
   - `nvcc --list-gpu-arch` and `nvcc --list-gpu-code` (must contain `compute_90` and `sm_90`);
   - official NVIDIA CUDA 12.6 host-compiler compatibility evidence. Record the exact official support reference and do not guess host support.
3. If any version/architecture/host-compatibility requirement fails, stop. Do not switch toolkit, host compiler, architecture, generator, flags or build profile.
4. Make a fresh unique `diagnostics/fused_slow_state_v2_1/build-<id>` directory only by the documented configure command. Check that it does not exist and is not a symlink immediately before configure. Never reuse a cache; if configure creates a directory and then fails, preserve it and use no retry in that path.
5. Use only the README's exact Release / Unix Makefiles / sm_90 configure command and `cmake --build "$BUILD" --verbose -j2`. Do not inject flags, toolchains, launchers, environment overrides or extra libraries. Do not touch root CMake or inference defaults.
6. Preserve full configure/build logs, CMakeCache, compile_commands, both link.txt files, generated CUDA/CXX Compiler.cmake, architecture-evidence, and executable hashes. Review A/B command normalization and profile evidence.
7. Create a unique `toolchain-approved-<id>.json` copied from the example template (never overwrite the example), populated only from actual command outputs and descriptors. Mark official host support reviewed only when the official compatibility evidence has actually been checked.
8. Run `capture_build_manifest.py` using:
   - implementation commit `657ddbceb54780c87ac49da7dedf53e5045807fc`;
   - source review reference = the third FDR-04 static review linked above;
   - actual build directory, toolchain attestation, existing official images/labels/model/manifest paths;
   - a new, exclusive `build-manifest-<id>.json` path.
   Do not regenerate MNIST, labels, model, or official manifests.
9. Do not run either built executable yet. Do not query CUDA device properties outside the actual later infer processes.

## 4. Mandatory independent build-evidence review checkpoint

After Stage A and Stage B pass, stop and publish a complete handoff for ChatGPT review before the Pilot. This is not a request for another owner approval: the owner has already authorized the Pilot conditionally. It is the required independent review of the actual build evidence that the runtime's phase approval contract demands.

Publish or make reviewable:

- exact checkout commit/status and source inventory;
- Python/test/schema outputs and exit codes;
- host/toolchain versions and official host-support reference;
- full configure/build logs;
- CMakeCache, compile_commands, both link.txt files, compiler metadata and architecture evidence;
- toolchain attestation and build manifest, including their SHA256;
- A/B executable sizes and SHA256;
- model/image/label/official-manifest descriptors and hashes;
- exact isolated paths, build ID, and any warnings/errors.

Keep all raw evidence. If any file is too large or cannot be safely committed to GitHub, preserve it on the remote host and provide its exact read-only path plus SHA256 inventory. Do not omit evidence or claim a successful build based only on a generated manifest.

Then stop. ChatGPT will independently review the actual build manifest/evidence and publish a phase-specific build review reference. If it passes, the current owner authorization is sufficient to proceed to Pilot without asking the user to approve the same phase again. If it fails, stop and request a narrowly scoped correction/decision.

## 5. Stage C — H20 Pilot, only after build review passes

The current owner authorization covers **only** the pre-registered `pilot` phase.

Frozen protocol:

- 12 pairs; 6 AB and 6 BA; 48 fresh infer processes total.
- 24 external warmup processes + 24 formal measurement processes.
- Each process performs the full official 10,000-image inference; batch=512; backend=fused; inner warmup=512.
- A = `infer_host_timed`; B = `infer_stage_timed`; same isolated build and same frozen source/profile.
- Pilot schedule SHA256: `83870828e02291378bae1d5f204347cc21c9d741070ab8e0ff8de905b5608316`.
- Expected device constraints: name `NVIDIA H20`, compute capability 9.0.
- Optional identity policy: `require_available` for both CUDA device UUID and PCI bus ID; if either is unavailable, fail closed and stop. Do not relax the policy.
- `pilot_relative_difference_threshold = 0.10` (10%) is a predeclared **descriptive discrepancy flag only**, not a pass/fail performance threshold, not an instrumentation-bias allowance, and not a reason to discard data.
- Approved CUDA environment must exactly match the captured build manifest.
- Use a fresh, unique `runs/<run-id>` directory. Verify it does not exist and is not a symlink. Never resume or overwrite.
- Create a phase-specific `approval.json` only after the independent build review passes. Bind it to the exact build-manifest SHA256, pilot schedule SHA256, unique run ID, captured environment, H20 constraints, the identity policy above, threshold 0.10, and the independent build-review reference. Set `status=owner_approved` because this task records the owner's explicit authorization; the approval JSON is not a cryptographic signature.
- Execute `run_diagnostic.py --phase pilot` only. No Window1/Window2 chaining.

Stop the entire Pilot on any nonzero exit, timeout, interruption, CUDA error, device/environment mismatch, prediction disagreement, invalid output, log/checkpoint persistence failure, or other mandatory validation failure. No retry, replacement sample, rerun, manual cleanup, GPU reset, killing unrelated processes, or data repair. Preserve partial evidence and report `failed_incomplete`.

If all 48 processes pass, the only permitted result is `completed_awaiting_review` / `feasibility_complete`. It is **not** final performance acceptance, not proof of unbiased instrumentation, not causal root-cause evidence, and not authorization for Window1/Window2. Preserve all slow samples and report the complete statistics and all 3×3 paired state cells.

## 6. Evidence and publication

- Keep the full run directory and raw stdout/stderr on the H20 host.
- Publish the complete run JSON artifacts, all raw text logs when within repository limits, and a SHA256 inventory to the isolated code/evidence branch so ChatGPT can independently audit them. If raw files cannot be published, preserve them immutably on the H20 host and provide exact paths plus a complete inventory; clearly mark what ChatGPT cannot directly inspect.
- Write a dated Codex inbox report and handoff. Include commands actually run and not run, all exit codes, hashes, exact host/device/runtime metadata, process count, completed/incomplete pair count, accuracy and prediction hashes, full timing distributions and paired states.
- Do not write new runtime source to main, do not merge, do not change v0/512, and do not run finalization/packaging.
- Update branch-local `CODEX_LATEST.md` only after immutable evidence/report/handoff are committed. Do not claim any stage until the underlying raw evidence exists.

## 7. Required final status vocabulary

Report separately:

- **Completed:** exactly which stages/actions ran.
- **Observed:** actual test/build/device/Pilot outputs with evidence paths/hashes.
- **Inference:** clearly labeled interpretation only.
- **Blocked/failed:** any inaccessible host, missing compiler, unsupported toolchain, test/schema/build failure, or missing evidence.
- **Not performed:** every later phase or prohibited action.

If Codex cannot reach H20 from its own environment, state that plainly. Do not treat the user's local SSH alias, Windows paths, or previous H20 logs as current access evidence.
