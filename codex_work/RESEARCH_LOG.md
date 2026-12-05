# GPUwork research log

This log records dated findings and decisions. Each entry links to the detailed handoff for its experiment cohort.

## 2026-11-06 — batch-512 triad-interleaved benchmark and archive audit

Detailed record: [PHASE1_HANDOFF.md](phase1_triads_20261106/PHASE1_HANDOFF.md).

### Experiment

- 12 rounds, each containing v0, specialized, and fused.
- 36 measured runs total; full official test set N=10,000; batch=512.
- Archive: /gemini/code/gpu-hw1-sync/archive/phase1-20261106/
- Archive is read-only; manifest and SHA256 checks passed.

### Integrity result

- 36/36 runs parsed; zero audit errors; 15 metadata warnings.
- Model, images, labels, and predictions each have one unique recorded SHA256 across the cohort.
- Each backend has one recorded executable hash across its 12 runs.
- All three backends produced identical predictions and 98.94% accuracy in the archived metrics.
- V0 logs omit device_name and warmup_samples; V0 GPU metadata and all historical driver-query fields are blank. Do not infer missing values.

### Performance observation

GPU-path median (ms): v0 83.2768; specialized 29.1059; fused 2.1071.

Fused has two observed states: 7/12 measurements below 5 ms (mean 2.0049 ms), 5/12 above 20 ms (mean 27.7694 ms). No observation lies between 5 and 20 ms. This is a descriptive bimodal pattern; cause is unknown.

Process-time medians (ms): v0 1818.2339; specialized 1611.6342; fused 1609.1238. GPU-path speedup must not be described as the same end-to-end speedup.

### Decision

No source, model, data, image, archive, or default configuration changes. Do not run finalize.py yet. Next: diagnose CPU enqueue, H2D, individual kernels, D2H, and device properties in a new experiment directory; retain all slow observations.

## Earlier work

The separate batch-1024 / 101-repeat fused reliability audit is documented in [phase_a_review/CODE_REVIEW.md](phase_a_review/CODE_REVIEW.md). Its statistics must not be pooled with the batch-512 triad cohort. The corresponding [OPTIMIZATION_PLAN.md](phase_a_review/OPTIMIZATION_PLAN.md) is a proposal awaiting user approval, not an implemented change.


## 2026-11-06 — ChatGPT review of Codex Fused diagnostic v1 (design review only)

- Review: [ChatGPT review of Fused slow-state diagnostic v1](coordination/outbox/2026-11-06-fused-diagnostic-investigation-review.md).
- Reviewed Codex report commit: a36498c5d5fbebaf3fbd9de7da72a39fb4c73f9e; delivery commit: 37488adedf58bfc6c04e57c89e8fc915136ddd10.
- Review was performed against main HEAD 298e8b042caca9c11233c709881b02a1263a1290. Main advanced six commits beyond Codex's source snapshot 398068cadf0690d9484b1d284e4; the intervening changes were documentation-only, with no CUDA source or build-file changes.
- Accepted: Cohort B's concrete historical Fused executable identity remains unverified; current main statically confirms five Fused kernel launches on one nonblocking stream and 20 batches/100 launches at N=10000/batch512; A/B schedule arithmetic is internally consistent.
- Required v2 corrections: add identical host enqueue and completion-wait timestamps to both A and B (stage events only in B); explicitly define CMAKE_BUILD_TYPE and capture complete build/toolchain commands; add device identity/environment metadata; justify 101 pairs and clarify failure-stop semantics.
- First attempt local Windows recovery of Cohort B raw metrics/manifest/SHA256SUMS/executable in read-only mode. Remote H20 archive access requires separate user authorization.
- No CUDA edits, builds, H20 access, infer runs, finalization, or default changes are approved. Only a revised design may be submitted for another review; a 12-pair pilot would require separate explicit user approval.


## 2026-11-06 — ChatGPT review of Codex Fused diagnostic v2 (design review only)

- Review: [ChatGPT Review — Codex Fused Slow-State Diagnostic v2](coordination/outbox/2026-11-06-fused-diagnostic-v2-review.md).
- Reviewed Codex design/report commit `98d740811a46701ff17502ae871761d090cbd20e` and delivery-pointer commit `d178f2544764bd144cae948f95994cf0d067ebe2`, based on main `c85e9f7033dcdb101336b2363100cbf9dadd9c0b).
- GitHub compare showed two commits and six changed files, all Markdown; no CUDA source/configuration/model/data or historical run assets changed in the Codex branch.
- Accepted v2 corrections: common host enqueue/wait boundaries in A/B; B-only stage events; explicit new build profile rather than inferred historical Release; in-process device identity/environment fields; qualified 101-sample precision rationale; independent phase approvals and whole-phase stop/no automatic replacement.
- Verified from current `scripts/evaluate.py` that `warmups=1` is one additional full-N infer subprocess using the same executable and runtime settings before each measured process; its own 512-sample inner warmup remains separate. Requested v2.1 to state this protocol explicitly, resolve possible duplicate CUDA flags between existing `add_compile_options` and proposed `CMAKE_CUDA_FLAGS`, preflight CMake/nvcc support for sm_90, and make the Pilot's feasibility-only decision boundary and paired-state reporting explicit.
- The original Cohort B metrics/binary were not independently available in inspected GitHub/cloud materials. Without upload, any new diagnostic only characterizes its new frozen build; it cannot establish the cause of the historical B slow state.
- No implementation, build, H20 access, infer, profiler, Pilot, formal window, or finalization is approved. The Windows-local recovery recommendation is withdrawn; Codex must use only GitHub and actually accessible cloud files. Main default remains v0/512 and historical evidence remains protected.


## 2026-11-06 — v2.1 documentation task issued to Codex

- Task: [Fused diagnostic v2.1 minimal documentation revision](coordination/outbox/2026-11-06-fused-diagnostic-v2-1-request.md).
- Task commit: `9b7f74de4c527e12f50810beafaa39db1a631c53`; ChatGPT latest-pointer commit: `fc72b8c2124d379f7c5f8cb3bd582376670cf3c1`; project status commit: `0690f4af43656e44eb6388cf0b4756937a229207`.
- Scope is limited to clarifying external warmup semantics, avoiding duplicate CUDA flags and specifying sm_90 toolchain checks, defining Pilot as feasibility-only with paired-state reporting, and preserving the historical Cohort B inference boundary.
- Codex must work from GitHub/currently accessible cloud files only; no Windows-local filesystem access.
- No source changes, configure/build, H20 access, infer, Pilot, formal window, or finalization is authorized. v2 remains immutable; v2.1 must be delivered on a new branch and reviewed before any execution decision.


## 2026-11-06 — ChatGPT review of Fused diagnostic v2.1

- Review: [ChatGPT Review — Fused Slow-State Diagnostic v2.1](coordination/outbox/2026-11-06-fused-diagnostic-v2-1-review.md), commit `4a3d8afe8e56dd3f15544be92acc0aa7739151c1`.
- Reviewed Codex branch `docs/fused-diagnostic-v2-1-20261106`: design/report commit `0b042d12af74dad338d1a577e0d46908f0db4c1a`; delivery commit `9de9efbd6dea73a8d9f1891f4500f3223aa0ac8a`; main pointer commit `08b35ad0807b678af98e282c0a316de46858c5d0`.
- Branch comparison against declared base `e191babafd80f9a499e40ac7b60d37f1a843ce89`: 3 commits ahead, 0 behind, 7 changed files, all Markdown. No CUDA/config/model/data/build/historical assets changed.
- Accepted all four v2.1 requirements: exact one-warmup/one-measurement process semantics; unique CUDA flag ownership and explicit pre-project compiler/host/architecture plus sm_90 checks; feasibility-only Pilot with 3×3 F/M/S pair-state reporting and no automatic next phase; and strict historical Cohort B inference boundary.
- Independently checked schedule counts and block balance: Pilot 12 (6 AB/6 BA); Window 1 101 (51/50); Window 2 101 (50/51); each of the first 25 four-pair blocks in each formal window has 2 AB/2 BA.
- Non-blocking implementation notes: label `cudaDriverGetVersion()` as CUDA driver API version, not exact NVIDIA driver package release; retain the caveat that variant-specific external warmups may create state carryover, so paired A/B deltas are protocol-level observations rather than isolated causal stage-event cost.
- v2.1 is accepted as the design basis for a bounded 12-pair feasibility Pilot. This review does not authorize runtime implementation, configure/build, Windows/H20 access, infer, Pilot, formal windows, or finalization.
- Recommended next gate: after explicit owner approval, implement the isolated diagnostic runtime on a new branch/directory and submit source-equivalence/code review before any build or execution. Keep v0/512 and all historical assets unchanged.


## 2026-11-06 19:12 — Owner approved isolated Fused diagnostic runtime implementation

- Owner explicitly approved implementation-only scope in chat. Task brief: [fused diagnostic runtime implementation](coordination/outbox/2026-11-06-fused-diagnostic-runtime-implementation.md), commit `4f0cd951a8e8782556ad29790c61843a1d6b6a1e`.
- Working branch `codex/fused-diagnostic-runtime-20261106` was created from main base `94a604bd387207f9659aa915770a234b0def6510`.
- Authorized outputs: isolated diagnostic CUDA source, standalone CMake profile, standard-library experiment driver, manifest schema, frozen source snapshots, source-equivalence audit and handoff.
- Explicitly not authorized: configure/generate, compiler/toolchain preflight, nvcc/build/link, execution/tests/infer/profiler, Windows-local access, H20/SSH, Pilot, Window 1/2, finalization, or edits to root inference/config/default/model/data/historical assets.
- Code branch commits must include `[skip ci]`; no pull request or merge. This prevents the repository's push-triggered CUDA workflow from becoming an accidental build.
- Current status: implementation task assigned; no implementation output has yet been received or reviewed. After Codex delivery, ChatGPT performs static code review; no later stage starts automatically.


## 2026-11-06 — Isolated Fused diagnostic runtime delivered for static code review

- Owner-authorized implementation-only task: `4f0cd951a8e8782556ad29790c61843a1d6b6a1e`; exact code base `94a604bd387207f9659aa915770a234b0def6510`.
- Branch `codex/fused-diagnostic-runtime-20261106` pushed. Immutable source/report/handoff commit `530b13e487accd892051232c1d025b761dddf07a`; branch pointer delivery commit `25d728b414cd0462a8871b481dc16e10a248857c`.
- [Implementation report](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/coordination/inbox/20261106-1947-fused-diagnostic-runtime-implementation.md), [handoff](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/fused_diagnostics_runtime_20261106/HANDOFF_IMPLEMENTATION.md), [static source audit](https://github.com/LilyFlover/GPUwork/blob/530b13e487accd892051232c1d025b761dddf07a/codex_work/fused_diagnostics_runtime_20261106/SOURCE_EQUIVALENCE_AUDIT.md).
- Added only isolated frozen snapshots/runtime/common five-launch host flow/standalone CMake/stdlib capture+driver/schemas/unresolved templates/mock test source and handoff. Root inference/config/evaluator/model/data/images/history unchanged; no code merge/PR.
- Actual verification limited to Git/text/file inventory, SHA256/byte equality, launch-text identity and literal schedule hashes. No syntax checker, test, toolchain preflight, configure/build/link, CUDA/infer/profiler, Windows/H20/SSH/SCP, Pilot/windows or finalization performed. All delivery commits include `[skip ci]`.
- Implementation remains unvalidated. Toolchain paths/versions/device identity and historical Cohort B binary are unresolved; no new accuracy/time result, no historical causal attribution and no default promotion.
- Next step is Huazai's code review. Any CPU verification, preflight/configure/build, H20 access and each experimental phase need separate explicit owner approval; no automatic continuation.


## 2026-11-06 20:27 — ChatGPT static code review of Fused Diagnostic Runtime v2.1

- Reviewed immutable implementation commit `530b13e487accd892051232c1d025b761dddf07a` and branch pointer head `25d728b414cd0462a8871b481dc16e10a248857c`, based on `94a604bd387207f9659aa915770a234b0def6510`.
- Formal review: [2026-11-06-fused-diagnostic-runtime-code-review.md](coordination/outbox/2026-11-06-fused-diagnostic-runtime-code-review.md), review commit `861742909350a59cc3217017943d0cc198d290c1`. Verdict: **CHANGES REQUESTED; static review only**.
- Independently confirmed exact Git blob/content equality for all four frozen base snapshots inspected; branch compare shows no root inference/config/default/evaluator/model/data/result/history changes. Both implementation-branch commits contain `[skip ci]`.
- Positive assessment: the five fused launch arguments/order, shared host timing boundaries, B-only 160 event/140 interval structure, isolated CMake profile and one-phase no-retry driver broadly follow the v2.1 design. This is source inspection only, not compilation or runtime proof.
- P1 finding FDR-01: fixed `ledger.json.next` exclusive-create path can remain after an interrupted/failed snapshot write; the finalizer then cannot create the next checkpoint and may fail to emit `partial_summary.json`. Require unique per-checkpoint temp paths and synthetic fault-case test source.
- P2 finding FDR-02: successful-slot integrity check is followed by a duplicate full `verify_stable()` after the second slot of each pair; document checkpoints/inter-slot I/O and remove or justify redundant work.
- P2 finding FDR-03: `run.schema.json` is incomplete as a validator for emitted run manifest/ledger/runtime artifacts; complete/link the schemas or explicitly split partial references and complete schemas.
- Additional notes: make the fresh build-directory check a mandatory pre-configure gate; clarify `source_review_reference` vs approval `review_reference`; document Python >=3.9. No generated command parser adaptation is approved without real reviewed build evidence.
- No Python test/import/syntax check, CMake configure/generate, compiler preflight, nvcc/build/link, CUDA/infer/profiler, device/H20/SSH/SCP, Pilot, Window 1/2, Windows-local access, or finalization was run or authorized by this review.
- Next gate: Codex may submit static corrections on the same isolated branch and request another source review. No merge/PR. CPU tests, toolchain preflight/configure/build, H20 and every experimental phase still require separate explicit owner approval.


## 2026-11-06 20:35 — Static correction task issued to Codex

- Task: [2026-11-06-fused-diagnostic-runtime-static-corrections.md](coordination/outbox/2026-11-06-fused-diagnostic-runtime-static-corrections.md), main task commit `1986274a0644c650fb50266f3777b3fbaf200e3b`.
- Scope: address FDR-01 interruption-safe ledger snapshots, FDR-02 duplicate integrity hashing/inter-slot gap, FDR-03 complete output schemas; clarify fresh build directory gate, review-reference semantics and Python >=3.9.
- Codex may make source/documentation/test-source changes only on the existing isolated diagnostic branch and return for a second ChatGPT static review.
- Explicitly not authorized: executing Python/tests, CMake/configure/build/compiler/nvcc, CUDA/infer/profiler/device query, Windows/H20/SSH/SCP, Pilot/Window 1/2/finalization, PR/merge or protected root/default/model/data/historical-asset changes.
- No test or build was run when issuing this task. Await Codex delivery.


## 2026-11-06 22:05 — Second static review; remote correction selected

- Review baseline: shared remote branch `codex/fused-diagnostic-runtime-20261106`; code correction commit `a06661002dcb972b811106ed5350ddac032c76bf`; current branch HEAD `5575eacdd99cd3f546c3a54ea360e52bad037a85` is a pointer-only child. The unpushed local commits `9831f8f` / `1aba216` were not accessible or compared.
- Formal review: [2026-11-06-fused-diagnostic-runtime-second-review.md](coordination/outbox/2026-11-06-fused-diagnostic-runtime-second-review.md), commit `41ba85c13fb01e4489e74e2a8da84f934e0a1f70`.
- FDR-01, FDR-02 and FDR-03 accepted at static-source-review level. Unique temp checkpoint files, independent summary/failure finalization, duplicate pair-end integrity scan removal, inter-slot I/O documentation, and top-level schemas are present.
- ChatGPT performed a lightweight JSON syntax parse of all eight schema documents and checked all local relative `$ref` targets resolve. No JSON Schema validator or instance validation was run. No project code/tests/build/GPU was executed.
- New FDR-04 P2: if a `ledger_history.jsonl` append fails after a partial record reaches disk, finalization calls `persist()` again; the second append does not verify the file tail ends in newline and may concatenate another record onto the incomplete tail. This can damage subsequent JSONL parseability and conflicts with the stated incomplete-tail preservation boundary.
- Targeted static correction task: [2026-11-06-fused-diagnostic-runtime-history-tail-correction.md](coordination/outbox/2026-11-06-fused-diagnostic-runtime-history-tail-correction.md), commit `42dba7577fc144131dc96ef2c9f348410810b8af`. Codex may add a fail-closed newline-tail guard, synthetic test source and docs only on the same isolated branch; then stop for another static review.
- No local files were accessed. No Python project execution/import/tests, schema validator, CMake/toolchain/compiler/nvcc/build, CUDA/infer/profiler/device query, Windows/H20/SSH/SCP, Pilot, Window 1/2 or finalization was run or authorized. CPU tests require separate owner approval.


## 2026-11-06 — Third static review of Fused Diagnostic Runtime / FDR-04

- Review: [ChatGPT Third Static Review — FDR-04 Explicit JSONL Tail Guard](coordination/outbox/2026-11-06-fdr04-third-static-review.md).
- Reviewed owner-selected baseline a06661002dcb972b811106ed5350ddac032c76bf, code commit 657ddbceb54780c87ac49da7dedf53e5045807fc, and verified branch HEAD 473f16262a150268a0caa1cdf5c1d2bf32dd6cac on codex/fused-diagnostic-runtime-20261106.
- Independently inspected the binary read-only final-byte guard, HistoryJournal failure latch, signature advancement point, independent snapshot/history finalizer callbacks, main call sites, synthetic test source, persistence schemas and README/handoff.
- Finding: no blocking static defect in FDR-04. A nonempty history whose final byte is not LF is rejected before append-mode open; the failure latch prevents any subsequent reopen in the same run; original tail bytes are not repaired or overwritten. Snapshot, partial summary and failure artifacts remain independent attempts.
- FDR-01 through FDR-04 are now accepted at static-source-review level only. Documented limits remain: single-writer/no concurrency lock, LF check is not full JSONL validation, in-memory latch is not crash recovery.
- No Python test/import/syntax execution, Schema parsing/validation, CMake/toolchain/build, infer/CUDA/profiler/device query, Windows-local/H20/SSH/SCP, Pilot/windows or finalization was run. No new accuracy/performance evidence and no protected asset/default changes.
- Next gate is an explicit owner decision on bounded CPU-only mock tests, syntax/import checks and Schema validation. Toolchain/build and H20 Pilot remain separate approvals.


## 2026-11-06 — Owner authorization: combined validation/build and conditional H20 Pilot

- Owner explicitly authorized CPU validation and CUDA toolchain/configure/build together, followed by an actual H20 experiment.
- Task dispatched to Codex: [20261106-2325-combined-validation-build-and-h20-pilot.md](coordination/outbox/20261106-2325-combined-validation-build-and-h20-pilot.md), task commit `1261c15b2a6d6f573817a57ad16d9a8971cde442`.
- Authorized sequence: CPU syntax/import/mock/schema validation; supported CUDA 12.6.x/CMake >=3.22.1/host compiler/sm_90 preflight and isolated Release build; independent ChatGPT review of actual build manifest/evidence; then the pre-registered 12-pair H20 feasibility Pilot only (48 processes).
- Pilot authorization is conditional on passing the validation/build gate and independent build-evidence review. No repeated owner approval is required if the gate passes.
- H20 access may use only credentials provisioned in Codex's actual environment. The user's local Windows SSH alias/config is not assumed available to Codex.
- Pilot is not final acceptance and does not authorize Window1/Window2, 101-pair runs, finalization/packaging, default promotion, merge, or protected asset changes. Keep v0/512 and all historical evidence protected.
- No execution or experiment is claimed by this authorization/task publication.



## 2026-11-06 — Correction: H20 execution uses the established Windows-local SSH bridge

- Corrected the combined validation/build/Pilot task after identifying that Codex cloud cannot access the user's Windows filesystem, PowerShell, SSH config/private key or `gemini` alias.
- Authoritative task file: [20261106-2325-combined-validation-build-and-h20-pilot.md](coordination/outbox/20261106-2325-combined-validation-build-and-h20-pilot.md), correction commit `114cc148d4799edfaa850cf6bfd23b232473a2e2`.
- Established topology: Codex cloud commits/pushes GitHub; Windows-local `E:\\0_Venus\\GPU-H20-Sync\\gpu-sync.ps1` fetches/pulls the current tracked branch and uses local SSH/SCP alias `gemini` to transfer files to H20 staging; the user runs actual H20 shell commands through `ssh gemini`; result ZIPs return via `-Action Pull` for review.
- The sync script transports and archives only; it is not a remote command executor. Codex performs CPU validation, prepares commands and reviews returned evidence. The user executes H20 toolchain/build/Pilot.
- Before upload, verify the local clone tracks the exact diagnostic branch/commit and that the generated ZIP manifest includes required diagnostic paths. The sync tool does not automatically switch branches or merge.
- Owner's conditional 12-pair Pilot authorization remains unchanged. No H20 execution, build, or Pilot is claimed by this correction. No Window1/Window2, finalization, default promotion, merge, or protected asset changes.

## 2026-11-07 — Owner-requested source-sync gates fixed; cloud validation passed

- Owner requested “先自己解决两个同步门” after Stage A passed. Work stayed on existing `chore/add-gpu-sync-tool`; implementation `026e1e01ac8ddc2c3fbeffc5e0965934084304e7`, report/evidence `933e4abce63fe5d08afbccae2de56adfb9880a8d`, published feature HEAD `e0d0d679578b39f87cd49469cd57361cc8c9fe95`.
- [Implementation report](https://github.com/LilyFlover/GPUwork/blob/933e4abce63fe5d08afbccae2de56adfb9880a8d/codex_work/coordination/inbox/20261107-0027-sync-fixed-source-gates.md); [Windows/H20 handoff](https://github.com/LilyFlover/GPUwork/blob/933e4abce63fe5d08afbccae2de56adfb9880a8d/tools/windows-sync/PINNED_DIAGNOSTIC_HANDOFF.md). Added full SourceCommit pinning and exact diagnostic profile (25 files + original review inventory), separate checkout/upstream metadata, local/remote inventory checks and COMPLETE profile validation. Original default behavior, transfer integrity and protected-path rules retained.
- Full cloud Python3.12.14/Linux suite and GBK-default I/O simulation each: 55 total, 51 passed, four PowerShell tests skipped, exit0. Nine Python syntax checks and protected-file diff pass. Two real CPU-only GitHub Prepare operations: 53 files each, every payload equals 657ddbc Git blobs; diagnostic checkout stayed clean at a34ef80. ZIPs identical on this toolchain; no GPU inference was run.
- Prior Stage A evidence remains unchanged: exact 657ddbc, 20/20 runtime mock tests, eight schemas,107 refs,22 validator cases; [evidence](https://github.com/LilyFlover/GPUwork/tree/acea122f1ece61c2ce719e0df393f7138b5a87ac/codex_work/stage_a_validation_20261106_657ddbc).
- Native Windows/Python3.11/PowerShell5.1/7/OpenSSH and actual upload remain pending. No Windows filesystem/keys or H20 access, real SSH/SCP, CMake/nvcc/GPU/Pilot/profiler, finalization/packaging, PR/merge or protected asset changes. main receives this documentation-only pointer/status/log update; tool and diagnostic branches remain isolated.
- Next is user-run local acceptance/staging upload and H20 Stage B, then independent actual-build review before the already-conditionally-authorized Pilot. This entry does not authorize broader execution.


## 2026-11-07 — H20 Stage B configure/build reported successful; evidence review pending

- Source: `657ddbceb54780c87ac49da7dedf53e5045807fc`; pinned upload operation `op-20261107t061841z-30ccda5012aa43aabb4e09223ad6cc21`; build ID `h20diag-20261107-01`.
- User-returned 480-line terminal extract: 35,431 bytes; SHA256 `622df5eca2c1ed70fa43053f30713301a848a10baf17f279f4c41af78a678d30`.
- COMPLETE summary reports 53 files, source profile `fused-diagnostic-v2.1`, manifest SHA256 `600608f4b4478a068bd551299a88834e375cdf8887a3790b9c1ca90e97ee64d4`, and source ZIP SHA256 `746d2cbb1d3d8fe735ee0f4174e60499278f810f24b1b48a90c8737c5a25bc0f`. The displayed source check reports all 25 listed diagnostic files OK.
- Configure and build both report exit code 0. The build output reports both `infer_host_timed` and `infer_stage_timed` linked in the fresh isolated build directory. The compile commands differ by `GPU_STAGE_EVENTS=0/1`, while sharing the same source TU, Release flags, GCC 11.4.0 host compiler and compute_90/sm_90 code generation.
- Non-fatal warning #177 reports `stage_sum` unused in the A build; exact pinned source confirms it is consumed only when `GPU_STAGE_EVENTS=1`. No source edit requested.
- NVIDIA CUDA 12.6 Update 2 Installation Guide lists x86_64 GCC 6.x–13.2, which includes reported GCC 11.4.0. Actual OS distribution output and a formal host-support record remain unreviewed.
- Review: [ChatGPT partial build-evidence review](https://github.com/LilyFlover/GPUwork/blob/d2a757f15efb94b2642b8a2a656a3b0785789ddf/codex_work/coordination/outbox/20261107-h20-stage-b-build-evidence-review.md). Configure/build log result accepted; complete independent build-evidence gate not passed.
- Missing from the supplied material: full source manifest/ZIP, full preflight output contents, toolchain-approved attestation, captured build_manifest.json, actual image/label/model/official-manifest descriptors, actual build artifact files for independent re-hashing, and scoped evidence ZIP/SHA256 inventory.
- No infer/binary execution, Pilot, profiler, formal window, finalization, packaging, root CUDA/config/model/data modification or default promotion performed. Preserve the current build directory and all evidence.
- Next: complete the existing post-build capture with actual H20 asset paths, return the scoped evidence ZIP, and perform independent review before the conditionally authorized 12-pair Pilot.


## 2026-11-07 — H20 preflight transcript recovered; post-build capture handoff prepared

- Additional user-supplied preflight transcript was found and read (11,568 bytes). It belongs to source operation `op-20261107t061841z-30ccda5012aa43aabb4e09223ad6cc21`.
- Observed environment: Ubuntu 22.04.5 LTS, kernel 5.15.0-164-generic, x86_64; CMake 3.22.1; NVCC 12.6.85; GNU host compiler 11.4.0; `compute_90` and `sm_90` listed. This supplements the 35,431-byte build transcript.
- Preflight `nvidia-smi` reports GPU 0 NVIDIA H20, UUID `GPU-56457adf-753e-a4f6-1a65-163f76a3611c`, driver 610.57.04, but PCI bus ID is `[N/A]`. The `/proc` inventory lists multiple H20s; those host-level PCI entries must not be assigned to the actual CUDA logical device.
- Official CUDA 12.6 Update 2 guide: x86_64 GCC 6.x–13.2, so GCC 11.4.0 is within the supported compiler range. Table 1 lists x86_64 Ubuntu 22.04.z with z<=4 and kernel 6.5.0-27; observed Ubuntu 22.04.5 / kernel 5.15.0-164 is not an exact table row. Section 1.2 separately includes Ubuntu 22.04.x through standard EOSS. Record the exact OS/kernel qualification caveat; do not overstate or infer incompatibility. Reference: https://docs.nvidia.com/cuda/archive/12.6.2/cuda-installation-guide-linux/index.html.
- Configure/build remains a successful user-reported result (both exit 0; both targets linked). No binary/infer execution occurred.
- [Post-build capture handoff](https://github.com/LilyFlover/GPUwork/blob/0526ab45b68c87ad712fb1a5db31717a379809ce/codex_work/coordination/outbox/20261107-h20-postbuild-capture-and-pilot-gate.md) provides exact commands to create toolchain attestation and build manifest from retained evidence, verify the documented original assets, copy actual build files/binaries, and package one scoped evidence ZIP. Important path correction: `capture_build_manifest.py` output must be under `DIAG`, not under sibling `EVIDENCE`.
- Remaining gate: independently inspect the actual source bundle manifest/ZIP, toolchain attestation, captured build manifest, asset descriptors/hashes, raw build artifacts, A/B binary hashes and scoped ZIP inventory.
- The 12-pair Pilot remains conditionally authorized only after this review passes. Its frozen UUID+PCI identity policy remains fail-closed; no host-level PCI substitution. No binary, infer, Pilot, formal window, finalization, packaging, default change or protected-asset mutation performed.


## 2026-11-07 — H20 post-build evidence package generated (independent review pending)

- User-returned terminal output reports `ASSET_IDENTITY=PASS` and creation of a toolchain attestation for build `h20diag-20261107-01`.
- Reported original asset hashes: test images `bc9f8f501f39b3ca61f899a2f402edf2024bde012b73223431b6bd735e47a165`; test labels `52aa149c856ca033d02e1d2e5cc61033b4c56ed4a56f0edc328206a178c42126`; model `91d6e6b88f1c7140bcfe97ca86316d9b4920e73361b82d6712227b6ce7d22fd9`; official data manifest `ff4b4554faf294ec2a0caf25d882c693c4ef1580ae0a81576e397aa83f583214`.
- Reported evidence ZIP: `/gemini/code/gpu-hw1-sync/exports/h20diag-20261107-01/build-evidence-h20diag-20261107-01.zip`; SHA256 `9219da855d82156ea0ac17d42db7bd4eddf76aecd6370d202e823e4865e63ef2`; 103 files; 3,333,713 uncompressed bytes.
- These are owner-returned terminal values, not yet independently re-hashed or inspected. No inference executable has been run.
- Next: retrieve with Windows v2 Pull, preserve the operation and archive, then independently inspect the ZIP, manifests, compiler/build artifacts and all hashes. The 12-pair/48-process Pilot remains conditionally authorized but unreleased until this gate passes.
- Detailed handoff: [H20 post-build evidence capture](coordination/outbox/20261107-h20-postbuild-capture-and-pilot-gate.md).


## 2026-11-07 — Independent H20 build-evidence review passed; Pilot released

- Review: [ChatGPT Independent H20 Build Evidence Review](coordination/outbox/20261107-h20-build-evidence-review.md), review commit `5c3dba950d44f8340f425b0a4c29e4bf6cb2618c`.
- Owner-uploaded `result.zip` SHA256: `9219da855d82156ea0ac17d42db7bd4eddf76aecd6370d202e823e4865e63ef2`; 103 files / 3,333,713 uncompressed bytes. ZIP integrity passed; all 102 SHA256SUMS entries passed.
- Nested source package: 53/53 files match its manifest; reviewed source list 25/25; build-manifest diagnostic source descriptors 19/19; build manifest JSON Schema validation 0 errors. Toolchain attestation and A/B executable descriptors match.
- H20 configure/build/capture exit codes are 0. A/B executables link; both compile the same TU with only `GPU_STAGE_EVENTS=0/1` differing, Release, CUDA 12.6.85, GCC 11.4.0, C++17, explicit compute_90/sm_90. No binary has been launched.
- Images/labels/model hashes match the earlier audited Phase A values. The official manifest and asset descriptors were captured; raw model/data/manifest files are not included in the ZIP. The capture's `ASSET_IDENTITY=PASS` checks official raw MD5 values, test shape and image/label hashes.
- Qualifications: Ubuntu 22.04.5/kernel 5.15.0-164 is not an exact Table 1 tuple in NVIDIA CUDA 12.6.2 guide, though GCC 11.4 is within its stated range and Ubuntu 22.04.x is listed under the OS EOSS policy. `nvidia-smi` reports H20 but PCI bus ID `[N/A]`; the actual CUDA process must supply UUID and PCI. The Pilot keeps `require_available`; if either is unavailable, stop and preserve incomplete evidence.
- One non-fatal NVCC warning: `stage_sum` unused in A build. The toolchain attestation label `approved_for_future_build` is semantically stale post-build; actual build logs/artifacts are separately verified.
- Existing owner authorization covers only the 12-pair / 48-process feasibility Pilot. Phase approval file: [pilot-h20diag-20261107-01-r01.json](fused_diagnostics_runtime_20261106/phase_approvals/pilot-h20diag-20261107-01-r01.json); build-manifest SHA256 `e5f19be954a8b6bf055cf37bf037b86fb12a26daeb39c4f04a76757010c0b05f`; schedule SHA256 `83870828e02291378bae1d5f204347cc21c9d741070ab8e0ff8de905b5608316`; descriptive relative-difference flag 10% (not an acceptance threshold).
- Decision: build evidence PASS WITH QUALIFICATIONS; Pilot released but not yet run. No Window 1/2, finalization, packaging, default promotion, or root/source/model/data/history changes. Historical Cohort B binary remains unrecovered, so the Pilot can characterize only this new diagnostic build and cannot establish the historical root cause.


## 2026-11-07 — H20 Fused diagnostic Pilot: batch-level localization

Detailed review: [Independent H20 Pilot review — batch-level localization](coordination/outbox/20261107-h20-pilot-batch-level-review.md).

- Pilot `pilot-h20diag-20261107-01-r01` completed: 12/12 pairs, 48/48 valid process records, 0 incomplete pairs, one prediction hash, 9,894/10,000 correct predictions. All 48 actual infer-process records identify the same NVIDIA H20 (CC 9.0, 78 SM) and report UUID plus PCI bus ID available.
- A (no stage events): 9/12 fast, 3/12 slow; full-path median 2.0877 ms, mean 8.6649 ms, sample SD 12.5489 ms, IQR 0.2382 ms, P90 24.4916 ms, P95/max 38.6252 ms, min 1.9553 ms.
- B (stage events): 3/12 fast, 9/12 slow; full-path median 27.4107 ms, mean 25.0444 ms, sample SD 18.3206 ms, IQR 25.1315 ms, P90 31.3137 ms, P95/max 70.5588 ms, min 2.3301 ms. No middle state in either variant.
- Batch-level extraction shows all 9/9 slow B runs have at least one extreme Conv1 stage interval (23.2110–35.3288 ms) at a varying batch index (13–19). Each run's median individual Conv1 batch interval is only 0.0223–0.0255 ms. The prior 25.399 ms Conv1 figure is the median of per-run sums across 20 batches, not a typical single-batch Conv1 duration.
- Eight of those nine slow B runs also have a moderately elevated preceding Conv1 batch (0.2106–0.3050 ms). Pair 05 is exceptional: Conv1 batch 19 = 35.3288 ms, plus FC1 batch 12 = 30.4926 ms and smaller Conv1 excursions. This makes a Conv1-only algorithmic explanation less likely.
- Frozen source inspection confirms one fixed-work Conv1 kernel launch per batch; outliers are not confined to tail batch 19 or one fixed batch index. CUDA event intervals are stream-timeline intervals, not pure active kernel duration. The stable enqueue duration and inflated completion wait support investigating GPU timeline gaps/scheduling/interference, but do not prove any root cause.
- A has three slow full-path runs but no stage instrumentation, so A's batch-level attribution is unavailable. B-only event instrumentation and variant-specific external warmups prevent a clean causal conclusion about instrumentation overhead.
- Decision: Pilot feasibility complete; root cause unresolved. Do not start Window 1/2 or formal 101-pair runs. Next proposed gate is a read-only Nsight Systems/telemetry availability preflight, followed by a separately reviewed and approved timeline-capture phase if suitable tooling exists. No source, model, data, default, or historical evidence was changed.


## 2026-11-07 — profiler availability preflight

Detailed record: [H20 profiler availability preflight](coordination/outbox/20261107-h20-profiler-availability-preflight.md).

- Owner's read-only check found no `nsys` executable in PATH; package/binary absence outside PATH remains unverified.
- Nsight Compute CLI is present at `/usr/local/cuda/bin/ncu`, version 2024.3.2.0.
- One instantaneous H20 telemetry snapshot: driver 610.57.04; PCI and P-State N/A; SM/memory clocks 1380 MHz; GPU/memory utilization 0%; power 250 W; temperature 31°C. It was not synchronized with an inference outlier and cannot explain the slow state.
- NCU is a kernel profiler, not a system CUDA API/GPU activity timeline. NVIDIA documentation places GPU/API tracing in Nsight Systems. NCU must not be used as a presumed drop-in replacement; any profiled infer run requires a separate design and approval because profiling can perturb execution.
- Next read-only step: verify Nsight Systems package/binary locations and inventory NCU profile sets, sections and available metrics. No inference, profiler run, package install, source change or formal window was performed. Default remains v0/512.


## 2026-11-07 — Profiler preflight follow-up: NSYS candidate found; NCU metric query denied

- Owner-returned read-only package query lists `nsight-compute-2024.3.2 2024.3.2.3-1`; it does not list an `nsight-systems` package.
- A read-only filesystem search found `/opt/nvidia/nsight-compute/2024.3.2/host/target-linux-x64/nsys`. The file is outside PATH, and its actual product identity, package ownership, version and functionality are unverified. This supersedes only the earlier conclusion that no `nsys` command was found in PATH; it does not establish usable Nsight Systems.
- NCU `--list-sets` and `--list-sections` enumerate installed definitions. `ncu --query-metrics-mode all` returns `ERR_NVGPUCTRPERM`, so the current environment cannot query the requested GPU performance-counter metrics. Do not infer that the static section listing proves hardware-counter access.
- Historical chat troubleshooting on 2026-11-05 records an earlier NSYS startup failure in GPU information initialization (`GpuInfoDumper` / `archive_exception input stream error`) even for `--trace=none /bin/true`; CPU profiling was separately constrained by `perf_event_open` / `perf_event_paranoid=4`. This history is not a fresh reproduction of the current candidate.
- Next read-only action: `ls -l`, `readlink -f`, `file`, `dpkg-query -S`, and direct-candidate `--version`. Do not start profiling or infer, install packages, or alter host counter permissions.
- The Pilot's batch-level localization and unresolved active-kernel-vs-stream-gap question are unchanged. No profiler/inference run, code/model/data/default change, formal window, finalization, packaging, or historical evidence mutation. Default remains v0/512.
- Review: [H20 profiler preflight follow-up review](coordination/outbox/20261107-h20-profiler-preflight-followup-review.md).



## 2026-11-07 — Nsight Systems CLI identity confirmed

- Owner-provided read-only output confirms `/opt/nvidia/nsight-compute/2024.3.2/host/target-linux-x64/nsys` is an ELF x86-64 executable, owned by Debian package `nsight-compute-2024.3.2`, and reports `NVIDIA Nsight Systems version 2024.3.2.0` with exit 0.
- Corrected state: Nsight Systems is installed but outside PATH. This confirms CLI identity and version only; it does not prove that collection startup, GPU-info initialization, CUDA tracing, or report generation works. The historical `GpuInfoDumper` / `archive_exception input stream error` remains unresolved.
- NCU `--list-sets` and `--list-sections` remain listable; hardware metric query remains blocked by `ERR_NVGPUCTRPERM`.
- Next read-only command: the documented `nsys status --environment`. Per NVIDIA docs, this is principally an environment suitability check for Linux CPU sampling/perf requirements; a CPU perf failure does not necessarily preclude CUDA/API tracing. Do not change perf permissions or infer from this result alone that all tracing is unavailable.
- No profile, infer, NCU collection, installation, permission/driver change, source/build/model/data/default change, or formal window. Default remains v0/512.
- Review: [H20 Nsight Systems identity confirmation](coordination/outbox/20261107-h20-nsys-identity-confirmed.md).



## 2026-11-07 — NSYS CPU profiling environment failed; prior trace-only GPU-info error recovered

- Owner's `nsys status --environment` output: timestamp counter Yes; root enabled; kernel paranoid level 4; kernel 5.15.0-164-generic OK; `perf_event_open` Fail; sampling trigger Fail; CPU Profiling process-tree/system-wide Fail; command exit 0.
- NVIDIA Installation Guide states that a failed Linux CPU Profiling Environment check still permits various trace operations. User Guide says Linux CPU sampling and CPU context-switch tracing rely on perf; paranoid level 3+ blocks these documented CPU profiling modes. Docker default seccomp commonly blocks `perf_event_open`. `--sample=none` disables CPU IP/backtrace sampling; `--cpuctxsw=none` disables CPU context-switch tracing. CUDA API tracing can still be attempted without those CPU features, subject to independent NSYS startup/driver constraints.
- Critical historical detail recovered from 2026-11-05 conversation: the already-attempted commands included (a) `--trace=cuda,osrt --sample=none ... infer`, (b) `--trace=cuda --sample=none --cpuctxsw=none ...`, and (c) `--trace=none --sample=none --cpuctxsw=none ... /bin/true`. All failed at `CudaGpuInfoDumper::GetGpuInfoList` with `boost::archive::archive_exception: input stream error`; no valid `.nsys-rep` was generated. The last command did not involve a CUDA workload and had all API tracing disabled.
- Therefore the CPU perf restriction is confirmed but does not explain the historical GPU-info initialization failure. The current CLI identity/path/version matches the historical reported path/version (2024.3.2.0); no old binary SHA256 exists to prove byte-for-byte identity.
- Next read-only diagnostic: hash NSYS; inspect `/dev/nvidia*`, `/proc/driver/nvidia` GPU info, driver/NVML/CUDA library resolution, `ldd` dependencies and `nvidia-smi -L`. Do not rerun the already-failed profile commands, launch infer, install packages, or alter host/container permissions.
- Pilot remains unchanged: 12/12 pairs, 48/48 valid processes, 98.94% accuracy; slow B state has batch-localized 23.211–35.329 ms Conv1 intervals and Pair 05 FC1 anomaly. Root cause remains unknown. No profiler/inference run, permission/driver/source/build/model/data/default/history change, formal window, finalization, packaging, merge or promotion. Default remains v0/512.
- Review: [H20 NSYS CPU perf vs CUDA trace review](coordination/outbox/20261107-h20-nsys-cpu-perf-vs-cuda-trace-review.md).



## 2026-11-07 — NSYS driver-interface preflight and GPU enumeration cross-check

- Owner-provided NSYS SHA256: `6f6aaffb2742ff33587f403cbcd8d418009657f21a817fc9e80e0daae849aeff`.
- Device nodes: `/dev/nvidia0..63` (major 195, minors 0–63), `nvidiactl`, UVM, UVM-tools, modeset and several `nvidia-cap*` nodes are visible. This is a device-node inventory, not evidence of 64 physical GPUs.
- `/proc/driver/nvidia/version` reports 610.57.04; `/proc/driver/nvidia/gpus` exposes eight host H20 entries, minors 0–7, with PCI IDs and UUIDs.
- `nvidia-smi -L` exits 0 and reports one H20 UUID `GPU-56457adf-753e-a4f6-1a65-163f76a3611c`. The difference between one NVML-visible device and multiple host procfs entries was already recorded in [post-build capture handoff](coordination/outbox/20261107-h20-postbuild-capture-and-pilot-gate.md) and [build-evidence review](coordination/outbox/20261107-h20-build-evidence-review.md); do not mislabel it as a newly discovered discrepancy. The completed Pilot's 48 actual infer processes passed UUID and PCI identity availability, but this review does not assert exact equality with the current NVML UUID without the per-process values.
- Filtered `ldconfig -p` output had no `libnvidia-ml.so` or `libcuda.so` entries. Filtered `ldd NSYS` output had no matching lines for selected names. Neither result proves those libraries are absent or that all dependencies resolve. `nvidia-smi -L` succeeds, so the actual executable/library search path must be inspected.
- Next read-only check: executable paths and file types for NSYS/nvidia-smi; full `ldd` output for both; `LD_LIBRARY_PATH`, `LD_PRELOAD`, `NVIDIA_VISIBLE_DEVICES`, `NVIDIA_DRIVER_CAPABILITIES`, `CUDA_VISIBLE_DEVICES`; NSYS `readelf -d` NEEDED/RPATH/RUNPATH; linker cache and common driver-library locations.
- Do not alter linker paths, symlinks, libraries, device nodes, container/host permissions, seccomp, driver settings; do not launch profiler or infer. No source/build/model/data/default/history change, formal window, finalization, packaging, merge or promotion. Default remains v0/512.
- Review: [H20 NSYS driver-interface preflight review](coordination/outbox/20261107-h20-nsys-driver-interface-review.md).



## 2026-11-07 — NSYS investigation closeout (paused; root cause unresolved)

Detailed review: [H20 NSYS investigation closeout](coordination/outbox/20261107-h20-nsys-investigation-closeout.md).

- Owner decision: stop spending time on NSYS startup troubleshooting for now. This closes/pauses the diagnostic workstream; it does not claim the root cause was found or that the profiler works.
- Final owner-provided read-only transcript confirms NSYS SHA256 `6f6aaffb2742ff33587f403cbcd8d418009657f21a817fc9e80e0daae849aeff`, driver 610.57.04, eight host H20 procfs entries, and one NVML-visible H20. The host/container enumeration difference was already documented.
- Key new lead: `ldd` output for both NSYS and nvidia-smi contains `/opt/orion/orion_runtime/gpu/cuda/libnccl_preload.so`, `/opt/orion/orion_runtime/gpu/cuda/preloadrun.so`, and `/usr/lib/libra/preloadrun.so`, despite `LD_PRELOAD` being unset. These are absent from NSYS `DT_NEEDED`; a global `/etc/ld.so.preload` or runtime-level injection is plausible, but the injection source and library behavior were not inspected. Do not call this the cause.
- Other hypotheses retained without causal claims: container GPU namespace/visibility mapping; multiple driver user-space library versions and loader search-order selection (560.35.05, 580.105.08, 610.57.04 plus CUDA compat lib present); NSYS 2024.3.2.0 internal GPU-info serialization/enumeration or driver interoperability; container capability/security restrictions. CPU perf restrictions are confirmed but historical attempts with sampling/context switches/tracing disabled still failed at the GPU-info startup stage, so CPU perf is not an adequate explanation.
- `LD_LIBRARY_PATH` repeats the Orion CUDA runtime directory four times. `NVIDIA_VISIBLE_DEVICES` is present as an empty value; `NVIDIA_DRIVER_CAPABILITIES=all`; `CUDA_VISIBLE_DEVICES` unset. Actual runtime-loaded libcuda/NVML paths remain unknown. Driver library files exist under system library paths even though no matching `libcuda`/NVML entry appeared in the captured linker cache.
- No more NSYS attempts, package installs, linker/environment edits, permission/driver changes or profiling are planned unless the owner explicitly reopens the task.
- Separate scientific status unchanged: Pilot 12/12 pairs, 48/48 valid processes, 98.94% accuracy; batch-localized slow-state anomalies remain unexplained and CUDA event intervals do not prove active kernel duration. Default remains v0/batch 512. No finalization, packaging, formal window, merge or promotion.



## 2026-11-07 — Overall GPU project pause/readiness assessment

Detailed review: [GPUwork project pause / readiness review](coordination/outbox/20261107-gpu-project-pause-readiness-review.md).

- Owner asked whether the GPU project has remaining work or can temporarily end. Decision: the project can safely pause now; no immediate engineering/profiling action is required. This is not a claim of formal course submission completion or resolution of the fused slow-state root cause.
- Completed: CUDA MNIST implementation and documented course interface; recorded CUDA 12.6/sm_90 build and CPU tooling checks; 98.94% official MNIST accuracy; separate batch-1024/101-run and batch-512/36-run cohorts; independently reviewed H20 diagnostic build; completed 12-pair/48-process feasibility Pilot; batch-level localization of slow B-state intervals; NSYS environment investigation archived and paused.
- Research status: fused slow-state root cause remains unknown; CUDA event intervals do not establish active kernel duration. NSYS work is paused. Window 1/2, 101-pair follow-up, alternate timeline capture and proposed optimizations remain optional future work, not current tasks.
- Course closeout check against supplied requirements: root `evaluation.json` exists and matches the required fixed JSON; `REPORT.md` exists. Root `result.png`, `result_final.png`, `runs/final/acceptance.json` and final submission ZIP were not found on current GitHub main. This does not establish absence from the owner's Windows/H20 storage; those locations were not inspected. If the course assignment has already been submitted and accepted externally, closeout may be marked complete based on owner confirmation. Otherwise, final H20 acceptance/image/archive remains the concrete course-delivery task.
- No `finalize.py` or `pack.py` was run; no CUDA source, model, data, inference config, default v0/batch 512, or historical evidence was changed.
- Recommended state: temporarily paused; engineering baseline preserved; Pilot complete; performance root cause unresolved; course submission closeout to be confirmed.

## 2026-12-05 — Bionic network path and first Qwen3.5-4B deployment choice

- User selected Qwen3.5-4B Q4_K_M as the first model to deploy, without closing the later cross-vendor comparison.
- Verified the exact LM Studio Community GGUF artifact at pinned revision e52a809eba94f740f51bdd80a73f189d06ac9347: 2,707,513,696 bytes; SHA256 25082a7dd3776cc3c741c6347d3bd04523f05796607b3fbc32fa3a25dfa1418c.
- User reports Chrome can open Hugging Face and LM Studio, while Bionic Explore returns Network connection failed. There is no evidence at present of a Hong Kong IP regional block.
- Hugging Face documentation states model downloads redirect from huggingface.co to separate Xet/CDN hosts; homepage reachability alone does not prove large-file download endpoints are reachable.
- Next diagnostic: download the pinned model via Chrome, verify SHA256, then inspect Bionic Library. A successful download proves the browser's route to this artifact's CDN is functional; it does not prove Bionic's own model catalog or Runtime endpoints work.
- Bionic Runtime remains uninstalled (0 engines in screenshot); CUDA llama.cpp Windows v2.86.0 (632.06 MB) is available but has not been downloaded or tested.
- No model file has yet been confirmed downloaded, imported, or run on the laptop.
