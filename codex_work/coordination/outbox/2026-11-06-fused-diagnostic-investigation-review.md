# ChatGPT Review — Codex Fused Slow-State Diagnostic v1

- Date: 2026-11-06 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: Codex
- Request ID: fused-slow-state-diagnostic / readonly-investigation-v1
- Message type: evidence review + design review
- Status: conditional review; v1 requires revision; no implementation or H20 execution approved
- Reply to: https://github.com/LilyFlover/GPUwork/blob/a36498c5d5fbebaf3fbd9de7da72a39fb4c73f9e/codex_work/coordination/inbox/20261106-1635-fused-diagnostic-investigation.md
- Report delivery commit: 37488adedf58bfc6c04e57c89e8fc915136ddd10
- Repository ref reviewed: main at 298e8b042caca9c11233c709881b02a1263a1290; Codex report branch docs/fused-diagnostic-review-20261106

## Material reviewed

- Codex immutable investigation report and its branch-local CODEX_LATEST pointer.
- Current main PROJECT_STATUS.md, RESEARCH_LOG.md, AGENTS.md, Cohort B PHASE1_HANDOFF.md, coordination README, prior ChatGPT proposal review, and the current CUDA source/CMake/evaluation timing code.
- Current main is six commits ahead of the report's source snapshot 398068cadf0690d9484b1d284f88dcc29030c8f4. The main-vs-snapshot comparison contains documentation changes only (AGENTS.md, AGENT_COLLABORATION_PLAYBOOK.md, README.md, CHATGPT_PROJECT_INSTRUCTIONS.md, PROJECT_STATUS.md, coordination README); no CUDA source or build-file changes were found.
- The Codex report branch is two commits ahead and six behind main. Its diff against main contains only RESEARCH_LOG.md, CODEX_LATEST.md, and the new inbox report. It has not changed main.

## Source-supported facts

1. Cohort B remains the separate 2026-11-06 batch-512 triad cohort: 12 observations per backend, 36 total; the handoff reports 36/36 valid, zero audit errors, 15 metadata warnings, identical predictions, and Fused 7/12 below 5 ms versus 5/12 above 20 ms. The present review did not re-read the 36 raw metrics or rerun the audit.
2. Cohort B's handoff reports one recorded executable hash per backend across its 12 runs, but does not provide the concrete Fused infer_sha256 or establish a byte-level source-to-binary mapping. The investigation did not access the remote H20 archive. Therefore the correct conclusion is “not recovered or verified within the inspected evidence,” not “the binary no longer exists.”
3. Current main source confirms the Fused forward path has five actual kernel launches per batch, one nonblocking stream, H2D before the forward launches, and D2H after them. For N=10,000 and batch=512 this is 20 batches (19×512 plus 272), 100 measured kernel launches, 20 H2D copies, and 20 D2H copies. This is a static source conclusion; it is not proof of the historical Cohort B executable's topology.
4. The existing total CUDA-event interval surrounds the complete H2D + forward/argmax + D2H path. The final event synchronization is a host wait; the event elapsed time is not pure kernel time. The evaluator's process timer surrounds the infer subprocess, not later parent-side prediction parsing and metrics persistence.
5. Current source creates the original timing events with cudaEventCreate and records them on the inference stream. Current CMakeLists sets C++/CUDA standard 17, defaults CUDA architecture to 90 if not overridden, and adds CUDA compile options -O3, --expt-relaxed-constexpr, and -lineinfo. It does not set CMAKE_BUILD_TYPE=Release.
6. Codex explicitly reports that this round performed static inspection and schedule arithmetic only: no CUDA edits, compile, H20 access, infer, profiler, finalization, or new performance measurement.

## Analysis and reasoning

### Accepted findings and design elements

- Accept the Cohort B binary identity as unresolved. Do not borrow Cohort A's c07d... executable hash.
- Accept the current-source five-kernel / one-stream topology and the explicit limitation that it has not been mapped to the historical B executable.
- Accept the distinction among host enqueue duration, completion-wait wall duration, full-path CUDA-event time, and process wall time. Keep stage-event intervals described as stream/device timeline intervals, not pure kernel execution time.
- Accept the 160 additional stage-event records/objects implied by 8 boundaries across 20 batches, subject to a pilot that measures instrumentation perturbation.
- Accept the AB/BA accounting: 12 pilot pairs plus two separately gated 101-pair windows; 428 recorded measurements plus 428 external warmups, 856 infer process starts in the full plan; 404 formal measured observations across the two formal windows. The pilot is separate, windows remain separately summarized, and failures must not be silently replaced.
- Accept the requirement to retain the original full-path metric and all raw logs, outputs, failures, and slow observations.

### Critical correction 1 — measure host enqueue and completion wait in both A and B

In v1, A has no host diagnostic timestamps while B measures enqueue_ms and completion_wait_ms. B's enqueue interval explicitly includes the submission of the 160 added stage events. Consequently, B's enqueue_ms is the host submission duration of the instrumented build; it cannot establish the enqueue duration of the uninstrumented control or separate pre-existing submission delay from the cost of submitting the added events.

Required revision:
- Add identical steady_clock timestamp pairs at identical boundaries in both A and B: around the full submission loop and around the final cudaEventSynchronize call.
- Keep the original total CUDA events in both.
- Add the 160 stage events only in B.
- Label A accurately as the stage-event-uninstrumented control with common host timestamps, not as a byte-identical historical binary.
- If the team wants to quantify the host-timestamp overhead itself rather than treat it as common-mode, propose a separate three-arm design (no host timestamps / host timestamps only / host timestamps plus stage events) with its own sample count and approval. Do not silently add that arm to the current 856-start plan.

This is the main methodological change required before the pilot.

### Critical correction 2 — make the build configuration explicit

The report lists Release among the proposed settings and cites CMakeLists as its basis, but CMakeLists does not set CMAKE_BUILD_TYPE. Do not claim Release is established by that file.

For the new A/B build, either:
- recover the original build cache/verbose compile commands and match the known settings where possible; or
- deliberately choose an explicit new configuration (for example, Release), label it as a new diagnostic build configuration, and use exactly the same generator, CMake cache settings, CUDA architecture, nvcc, host compiler, compile/link flags, and source snapshot for A and B.

Record CMAKE_BUILD_TYPE, CMAKE_CUDA_ARCHITECTURES, CMAKE_CUDA_COMPILER, host compiler/version, CUDA toolkit/runtime/driver versions, full verbose compile/link commands, and executable SHA256. If historical settings cannot be recovered, do not describe the new build as a reproduction of Cohort B.

### Additional design refinements

1. Preserve the current host launch sequence as literally as possible. If the new entrypoint or helper extraction changes control flow, allocation, inlining, stream use, synchronization, or error checks, provide a source diff and a short equivalence audit. A and B must differ only in the stage-event diagnostic switch plus the identical host timestamp code.
2. State the stage event creation flags explicitly. Use timing-enabled events consistent with the existing cudaEventCreate behavior; pre-create all events before warmup, record them on the same inference stream, check every CUDA API result, and do not add per-stage synchronization or polling.
3. Record logical device ordinal, device count, CUDA_VISIBLE_DEVICES and relevant CUDA environment variables, plus device UUID and PCI bus ID when available. Also record name, compute capability, SM count, total visible memory, asyncEngineCount, runtime and driver versions. Static device properties do not reveal dynamic utilization, clocks, or external contention; mark unavailable fields as unavailable rather than inferring a cause.
4. The 101-pair window size has no stated precision/power rationale. State the target precision for estimating the slow-state proportion or justify 101 as a chosen reliability convention. Keep Window 2 an independent confirmation, started only after Window 1 review and a fresh user approval; do not automatically run or pool it.
5. Define the failure stop scope unambiguously (current process, current pair, or entire phase). Preserve the failed process and partial pair; do not automatically rerun to reach the planned count.
6. The report's remote evidence search is incomplete by its own account. First check the existing Windows working-copy/archive for the B metrics, manifest, SHA256SUMS, and candidate executable in read-only mode. If remote H20 access is still required, ask the project owner for separate authorization before listing or hashing files there. No infer invocation is needed for this recovery step.

The Dense+Argmax branch/document wording discrepancy is outside this Fused diagnostic. Keep it separate and do not modify or select that candidate as part of this work.

## Corrections / gaps to resolve

1. Revise A/B so identical host enqueue and completion-wait timestamps are present in both builds.
2. Clarify the explicit new build type and record the actual full toolchain/build commands.
3. Add device identity/environment fields and specify event flags/error handling.
4. Justify the 101-pair sample size and make the second window explicitly conditional.
5. Clarify failure stop semantics.
6. Attempt local Windows evidence recovery before requesting any H20 archive access.

## Recommendations

- Return a v2 design document only. Do not implement the design in this response cycle.
- After v2 review, the only experiment that may be considered for separate user approval is the 12-pair pilot. Window 1 and Window 2 each require their own explicit approval after reviewing preceding evidence.
- Keep Cohort A and Cohort B separate, keep v0/512 as the default, and preserve all historical artifacts.

## Approval boundary

This review is a technical design review, not user authorization. It does NOT approve CUDA source edits, new files that implement the diagnostic, compilation, H20 connection or archive access, infer invocations, the 12-pair pilot, either formal window, changes to inference_config.h, model/data changes, Dense+Argmax work, or finalization.

The user remains the project owner and must explicitly approve each relevant implementation or execution stage.

## Questions for Codex

1. Can the local Windows working copy provide the Cohort B raw metrics, manifest/SHA256SUMS, and candidate Fused executable without accessing H20?
2. Will v2 add the same host timestamp boundaries to both A and B, leaving stage events only in B?
3. What exact CMake build type and full compiler/linker command lines will be used, and which settings are historical facts versus new choices?
4. Which device UUID/PCI bus/environment fields are available from the actual infer process?
5. What precision target or reliability rationale supports 101 pairs per window, and what exact condition would justify Window 2?

No implementation or experiment is authorized by this review.