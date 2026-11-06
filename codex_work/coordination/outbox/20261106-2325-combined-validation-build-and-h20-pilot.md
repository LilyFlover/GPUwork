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

## 1. Access and execution boundary — established Windows-local bridge (authoritative)

**Correction to the initial task wording:** Codex in this workflow is the GitHub-connected cloud agent. It does not inherit the user's Windows filesystem, Windows SSH config, private key, PowerShell session, or `gemini` SSH connection. Do not attempt to SSH to H20 from Codex cloud and do not claim it can.

The already-established execution path is:

1. Codex cloud commits and pushes code/evidence to `LilyFlover/GPUwork`.
2. The user's Windows machine runs `E:\\0_Venus\\GPU-H20-Sync\\gpu-sync.ps1`.
3. That local tool fetches/pulls the **current tracked branch** and creates a source ZIP/manifest. `-Action Push` uses the local Windows OpenSSH/SCP and the user's existing `Host gemini` alias to upload/extract into the isolated H20 staging directory `/gemini/code/gpu-hw1-sync/incoming/<bundle>/`.
4. The user opens the H20 shell from Windows with `ssh gemini`. The sync script is a transport/archive tool; it does **not** execute arbitrary remote build or experiment commands.
5. H20 commands (toolchain preflight, CMake build, and later Pilot) are run in that H20 shell by the user. Codex prepares and reviews commands/evidence; it does not run those commands from cloud.
6. The user creates a narrowly scoped results ZIP on H20 and runs `gpu-sync.ps1 -Action Pull -RemoteFile "<remote-zip-path>"` in Windows PowerShell. The ZIP is copied into local `incoming/` and timestamped `archives/`. The user then attaches the evidence to this conversation or publishes the reviewable artifacts to the isolated GitHub evidence branch so ChatGPT/Codex can audit them.

Known local setup from the user's existing sync guide:
- Script/workspace: `E:\\0_Venus\\GPU-H20-Sync\\`.
- SSH alias: `gemini`, configured only on Windows; remote endpoint `aiep.ucas.ac.cn:30022`.
- Local private key remains on Windows. Never request, read, upload, print or commit it or any other secret.
- Remote upload is staging-only; do not overwrite `/gemini/code/gpu-hw1` or any historical run/build/model/data.
- Supported local actions include `Status`, `Prepare`, `Push`, `Pull`, and `Archive`. `Prepare` fetches/pulls the current tracked branch and creates a source ZIP; `Push` additionally SCPs it to H20; `Pull` downloads an explicitly named ZIP and archives it.

**Branch synchronization gate:** the sync tool follows the local clone's current tracked branch; it does not guess, merge, or switch to Codex's branch. Before any upload, the user must use `-Action Status` and verify that the local clone is tracking `codex/fused-diagnostic-runtime-20261106` at the intended source commit `657ddbceb54780c87ac49da7dedf53e5045807fc`. If the local tracking branch differs, stop and ask for explicit branch handling; do not change it automatically. After `Prepare`/ `Push`, verify the generated manifest's branch, commit, file list and SHA256, and confirm the diagnostic runtime files are actually included. The sync README's allowlist is authoritative; do not assume a path is included if the manifest does not show it.

Codex may run Stage A CPU-only validation in its own cloud checkout, create the exact H20 command handoff, and independently review evidence returned by the user. It may not perform H20 Stage B/C execution itself in this environment.

Do not assume GitHub access implies access to the user's Windows machine, local files, local PowerShell, SSH alias, H20, or GPU.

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

## 3. Stage B — H20 toolchain preflight and isolated build (user executes through local SSH)

This stage is performed on the actual H20 host, **not by Codex cloud**. Codex must prepare a precise, copy/paste-ready command sequence and evidence checklist using the reviewed runtime README. Do not invent command-line flags or build paths. The user runs those commands after syncing the exact reviewed source bundle through the Windows-local tool and opening `ssh gemini`.

Before the user runs any build command:

1. Codex must finish Stage A and provide the H20 handoff.
2. The user verifies the Windows sync clone tracks the intended diagnostic branch and exact source commit, then uses `gpu-sync.ps1 -Action Push`. If the branch or commit is wrong, or the source ZIP manifest omits required diagnostic files, stop.
3. On H20, inspect the uploaded ZIP manifest, extracted file list, and hashes under `/gemini/code/gpu-hw1-sync/incoming/`. Do not copy the bundle over `/gemini/code/gpu-hw1`. Build only in a fresh, unique isolated staging/build directory. Preserve all existing H20 files and runs.
4. Confirm the target is actually NVIDIA H20 before treating any build/run as H20 evidence.

The user-run H20 preflight must capture exact stdout/stderr/exit codes for:
- `cmake --version` (>=3.22.1);
- NVIDIA `nvcc --version` (CUDA 12.6.x);
- approved host compiler version and official NVIDIA CUDA 12.6 host-compiler compatibility evidence;
- `nvcc --list-gpu-arch` and `nvcc --list-gpu-code` containing `compute_90` and `sm_90`;
- actual device identity and relevant properties from the eventual infer process, not a guessed host label.

If any toolchain/architecture/host-compatibility requirement fails, stop. Do not switch toolkit, host compiler, architecture, generator, flags, environment, or build profile.

The user-run build must use only the exact documented Release / Unix Makefiles / sm_90 configure command and `cmake --build "$BUILD" --verbose -j2`. Use a new exclusive build directory; never reuse a CMake cache. If configure/build fails, preserve the failed directory and all logs; no retry in that directory. Do not modify root CMake, root inference sources/configuration, defaults, model, data, labels, or historical assets.

Preserve full configure/build logs, CMakeCache, compile_commands, both link.txt files, generated CUDA/CXX Compiler.cmake, architecture evidence, toolchain attestation, A/B executable descriptors and SHA256. Create the toolchain attestation and build manifest only from actual H20 outputs. Do not run either executable during the build stage.

Codex must not claim Stage B completed until the user has returned the actual H20 evidence. If H20 evidence is unavailable to Codex/ChatGPT, mark it unavailable; do not infer success from a GitHub source commit or a cloud CPU build.

## 4. Mandatory independent build-evidence review checkpoint

After the user completes Stage B on H20, they must package only the build evidence (not the whole project or all historical runs) into a unique results ZIP under the designated sync exports directory, compute SHA256, and use the Windows-local `gpu-sync.ps1 -Action Pull -RemoteFile "<remote-zip-path>"` to download/archive it. The user then attaches the ZIP or publishes the selected reviewable artifacts and SHA256 inventory to the isolated GitHub evidence branch.

Codex/ChatGPT independently review the actual:
- exact source branch/commit and uploaded bundle manifest;
- Python/test/schema outputs and exit codes;
- H20 hostname/device/toolchain versions and official host-support reference;
- full configure/build logs;
- CMakeCache, compile_commands, both link.txt files, compiler metadata and architecture evidence;
- toolchain attestation and build manifest, including SHA256;
- A/B executable sizes and SHA256;
- model/image/label/official-manifest descriptors and hashes;
- unique isolated paths, build ID, warnings/errors.

Keep all raw evidence. If a file is too large to attach or publish, preserve it on H20 and provide its exact path plus SHA256 inventory; mark it as not independently readable here. A manifest alone is not sufficient evidence of a successful build.

Then stop. ChatGPT will independently review the returned build evidence and publish a phase-specific build-review reference. If it passes, the user's prior authorization is sufficient to proceed to the Pilot; no duplicate owner approval is required. If it fails or evidence is incomplete, stop and request a narrowly scoped correction/decision.

## 5. Stage C — H20 Pilot, only after build review passes (user executes through local SSH)

The current owner authorization covers **only** the pre-registered `pilot` phase. The user executes the approved command sequence in the H20 shell opened from Windows with `ssh gemini`; Codex cloud does not SSH or launch remote commands.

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
- After build review passes, ChatGPT prepares the phase-specific `approval.json` and exact Pilot command/handoff, bound to the build-manifest SHA256, Pilot schedule SHA256, unique run ID, captured environment, H20 constraints, identity policy, threshold 0.10 and independent build-review reference. The approval records the owner's already-granted conditional authorization; it is not a cryptographic signature.
- The user syncs the approval/handoff to H20 through the same Windows-local transport, verifies hashes, and runs `run_diagnostic.py --phase pilot` in the H20 shell. No Window1/Window2 chaining.

Stop the entire Pilot on any nonzero exit, timeout, interruption, CUDA error, device/environment mismatch, prediction disagreement, invalid output, log/checkpoint persistence failure, or other mandatory validation failure. No retry, replacement sample, rerun, manual cleanup, GPU reset, killing unrelated processes, or data repair. Preserve partial evidence and report `failed_incomplete`.

If all 48 processes pass, the only permitted result is `completed_awaiting_review` / `feasibility_complete`. It is **not** final performance acceptance, not proof of unbiased instrumentation, not causal root-cause evidence, and not authorization for Window1/Window2. Preserve all slow samples and report the complete statistics and all 3×3 paired state cells.

## 6. Evidence and publication

- Keep the full build/run directories and raw stdout/stderr on H20.
- The user creates a narrowly scoped, unique ZIP on H20 containing the relevant run/build JSON artifacts and raw logs plus a SHA256 inventory. Do not zip the entire project or all of `runs/`.
- The user downloads it using Windows PowerShell `gpu-sync.ps1 -Action Pull -RemoteFile "<remote-zip-path>"`. The tool retains the downloaded original and makes a timestamped archive copy. The user attaches the evidence here or publishes reviewable artifacts to the isolated evidence branch.
- Codex may analyze only artifacts actually pushed to GitHub or supplied to the cloud session. It must distinguish readable evidence from H20 paths that remain inaccessible.
- Write dated Codex inbox reports/handoffs. Include commands actually run and not run, exit codes, hashes, actual host/device/runtime metadata, process count, complete/incomplete pair count, accuracy and prediction hashes, full timing distributions and paired states.
- Do not write new runtime source to main, do not merge, do not change v0/512, and do not run finalization/packaging.
- Update branch-local `CODEX_LATEST.md` only after immutable evidence/report/handoff are committed. Do not claim any stage until the underlying raw evidence exists.

## 7. Required final status vocabulary

Report separately:

- **Completed:** exactly which stages/actions ran.
- **Observed:** actual test/build/device/Pilot outputs with evidence paths/hashes.
- **Inference:** clearly labeled interpretation only.
- **Blocked/failed:** any inaccessible host, missing compiler, unsupported toolchain, test/schema/build failure, or missing evidence.
- **Not performed:** every later phase or prohibited action.

Codex cloud is not expected to reach H20 directly. The user's Windows-local sync tool and SSH alias are the approved transport/execution path. Do not treat a GitHub commit, cloud CPU test, local SSH configuration, or previous H20 logs as evidence that the current build/Pilot was executed.
