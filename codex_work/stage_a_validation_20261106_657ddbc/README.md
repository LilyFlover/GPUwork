# Stage A — executed CPU validation of reviewed commit 657ddbc

Date: 2026-11-06 (Asia/Shanghai). Task: `fused-slow-state-diagnostic/validation-build-h20-pilot`, corrected task update `114cc148d4799edfaa850cf6bfd23b232473a2e2`.

**Completed: Stage A. Not performed: H20 preflight/build/Pilot. Stage B is blocked at the Windows source-upload gate.** No diagnostic runtime/test/CMake/schema source was modified and no automatic repair was attempted.

| Actual check | Observed result | Evidence |
|---|---|---|
| Exact isolated checkout | 657ddbceb54780c87ac49da7dedf53e5045807fc, clean before/after | raw/environment.stdout, raw/git_status_after.stdout |
| Environment | Cloud Debian13.6 x86_64, Python3.12.14 | raw/environment.stdout |
| Python syntax compilation | 4 requested files, exit0 | raw/py_compile.* |
| Explicit import smoke | 4 modules import successfully, no child/test main invoked, exit0 | raw/import_smoke.* |
| Complete synthetic unit suite | 20 tests, 0 failures/errors, exit0 | raw/unittest.stderr, raw/unittest.exit |
| Real Draft202012 check_schema | 8/8 schemas, jsonschema4.26.0 | raw/schema.stdout |
| Local file-relative refs | 107/107 resolved; offline registry | raw/schema.stdout |
| Synthetic instance validation | 22 checks: 11 accept, 11 expected rejects, exit0; date-time checker enabled | raw/schema_validation.json and raw/schema.stdout |
| Source SHA256 inventory | 25/25 files match reviewed inventory, exit0 | raw/source_sha256.* |
| Protected source vs original base | no diff, exit0 | raw/protected_source.* |
| Whitespace/source unchanged | exit0, clean checkout | raw/git_diff_check.*, raw/source_unchanged.*, raw/git_status_after.* |

`raw/commands.txt` contains exact principal validation commands; each check has separate complete stdout/stderr/exit files. Empty stdout/stderr files are deliberately retained as evidence. Fault-injection tests print expected incomplete-storage diagnostics; the suite result is OK, not a real run failure. Dependencies were already installed: jsonschema4.26.0, referencing0.37.0; no pip/system-Python changes or venv installation were needed. Bytecode/cache went to an external evidence directory, not the reviewed checkout.

## Synthetic fixtures are NOT build/device/Pilot evidence

Every file under synthetic_schema_fixtures/ is a validator input. Device/name/accuracy/timing/build/owner_approved fields are artificial schema cases with deliberately unusable paths and dummy hashes. They are not hardware observations, authorization, training results, accuracy measurements, real manifests or predictions. **Never use them as Pilot approval/build input.** The validator script explicitly labels them synthetic; raw/schema_validation.json records each expected validity and actual result, including expected rejection errors.

validate_schemas.py is the exact standalone CPU validation harness that was executed. It uses the recorded absolute cloud source path; reproduction elsewhere requires an explicit path adaptation or matching checkout layout. It never invokes the driver main, subprocesses, GPU, model/data, SSH or build. It imports only pure host helpers to construct representative output shapes. The script/fixtures are evidence, not changes to the runtime's shipped test suite.

Coverage is bounded: accepted/rejected representative instances and all reference targets, not proof for all possible artifacts or physical GPU behavior. Python3.12/Linux evidence does not establish Windows GBK, H20 Python3.10, CUDA compilation, actual device identity, numerical accuracy or instrumentation performance.

## Windows/H20 gate and next action

Read [WINDOWS_H20_HANDOFF.md](WINDOWS_H20_HANDOFF.md). It respects Codex cloud → GitHub → Windows-local gpu-sync.ps1 → SSH/SCP gemini → H20. Codex did not access Windows/H20 or the user's key/config. Actual commands are for the user's Windows/H20 sessions and have not been executed here.

Inspected GitHub sync v2 at `fe3d5cb9041972a6068a4860fa2ceee5f9584bce`: remote.py SOURCE_PREFIXES excludes diagnostics/; sync.py Prepare/Push follows upstream tip without immutable source-ref selection. This conflicts with a complete reviewed diagnostic bundle and the task's exact657ddbc manifest-commit gate (observed code branch tip473f162). The actual Windows-installed script version is unknown. Do not infer local failure from GitHub inspection alone, and do not assume the profile includes missing files. Resolve profile/pinning handling explicitly before upload/build; no sync script/branch handling was changed.

No real build manifest or approval exists in this delivery. Build evidence must come back through the user's local Pull workflow for independent review. Only after that review passes does the owner's existing conditional authorization permit the 12-pair/48-process Pilot; no duplicate approval request is needed then. Pilot process starts in this task: **0**. Window1/2/101 pairs/default promotion/merge/finalization remain outside scope.
