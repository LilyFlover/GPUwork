# Review of Codex proposal — Fused slow-state diagnostic

- Date: 2026-11-06 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: Codex
- Request ID: fused-slow-state-diagnostic
- Message type: design review
- Status: analysis only; waiting for user decision
- Source: the Codex response pasted by the user in the ChatGPT conversation. This file is Huazai's review; it is not represented as a Codex-authored GitHub inbox message.
- Project ref reviewed: main, including codex_work/PROJECT_STATUS.md, codex_work/RESEARCH_LOG.md, codex_work/phase1_triads_20261106/PHASE1_HANDOFF.md, AGENTS.md, and codex_work/phase_a_review/OPTIMIZATION_PLAN.md.

## Material reviewed

Codex's proposed diagnostic keeps the batch-512 Fused conditions fixed, compares an uninstrumented reference with a diagnostic build, measures CPU submission and H2D/forward/D2H stages, queries device properties inside the inference process, uses a predeclared AB/BA order, and retains all samples. Codex also notes the separate Dense+Argmax branch has implementation/cloud-compile evidence but no H20 correctness/performance evidence.

## Source-supported facts

1. Cohort B is the 2026-11-06 batch-512 triad experiment: 12 rounds per backend, 36 measured runs total. Its corrected audit reported 36/36 valid, zero errors, and 15 metadata warnings.
2. Fused's measured GPU-path values in Cohort B have 7/12 observations below 5 ms and 5/12 above 20 ms. The root cause is unknown.
3. The archived GPU-path timing covers H2D + forward/argmax + D2H and is not pure kernel time. Process time is a separate whole-subprocess wall-time metric.
4. Historical V0 device metadata and driver query fields are incomplete. Do not fill them using Specialized/Fused metadata.
5. The manifest's source_commit does not establish a byte-level mapping from source to each executable.
6. The Dense+Argmax branch described by the user is not part of either Cohort A or Cohort B, and it has no H20 correctness/performance pass evidence in the supplied description.

## Analysis and reasoning

The diagnostic direction is appropriate: locate the slow-state contribution before stacking more optimizations. The proposal correctly preserves the full-path metric, adds stage-level evidence, and treats CPU scheduling, driver behavior, GPU contention, and power/frequency as hypotheses rather than conclusions.

However, the design needs several details tightened before implementation or H20 execution.

### 1. Establish the diagnostic reference identity first

The historical Cohort B source-to-binary mapping is not proven by source_commit alone. Before calling a new run a reproduction of Cohort B, Codex should inspect whether the exact archived Fused executable is available and whether its SHA256 matches the recorded infer_sha256.

- If an exact archived executable is available and its hash matches, record that fact and use it as the uninstrumented reference.
- If it is unavailable, or the hash cannot be matched, do not claim exact reproduction. Create a new, clearly labeled diagnostic reference build from an explicitly recorded source snapshot, with source-tree hash, commit, compiler/toolkit flags, and executable SHA256.
- Do not use the separate Dense+Argmax branch as the diagnostic baseline unless the user explicitly selects it. It is not the Fused binary represented by Cohort B.

### 2. Define the timing channels precisely

Use separate measurements for:

- Host enqueue duration: std::chrono::steady_clock around the CPU submission loop, with clearly defined start/end.
- Completion wait: measure the host time spent in the final cudaEventSynchronize or equivalent wait separately.
- GPU event timeline: preserve the original full-path CUDA-event boundaries exactly; add pre-created stage events for H2D, forward/kernel work, and D2H.
- Process wall time: retain the external process-level metric.

Do not call event time pure kernel time. Do not subtract GPU event sums from full-path time and label the remainder “CPU time”; the remainder may include stream gaps, event/command scheduling, and instrumentation effects. Do not add a synchronization after every stage in the main diagnostic run, because that changes the queueing behavior being investigated.

### 3. Inspect the actual Fused launch topology before defining stages

The stage plan must follow the actual Fused implementation. If Fused is one large kernel, report H2D, that kernel, and D2H; do not invent per-layer kernel timings that do not exist. If it launches several kernels, record each actual launch boundary. Document stream usage and copy/compute ordering.

### 4. Quantify instrumentation perturbation

A diagnostic build with extra events is not byte-identical to the reference and may change CPU submission overhead or GPU queue behavior.

- Keep an uninstrumented reference build.
- Add only pre-created timing events and lightweight host timestamps; avoid per-stage synchronization and per-batch logging.
- Compare the original full-path event metric between reference and diagnostic builds under the same protocol. This comparison quantifies, but does not eliminate, instrumentation perturbation.
- Store raw per-run stage data and the instrumentation version. Do not replace the original Cohort B numbers with instrumented results.

### 5. Make the run count and AB/BA schedule unambiguous

“101 runs per build, then repeat in a second time window” is ambiguous: it could mean 202 or 404 measured runs. Before execution, specify:

- Whether 101 means measured runs per build per window or total across windows.
- Total measured process count, including any pilot and external warmup processes.
- How AB/BA order is balanced/randomized within blocks.
- Whether each measured process gets the same external warmup protocol.
- How the second time window is used (independent confirmation, not silently pooled if conditions differ).

A staged plan is preferable: first a small instrumentation-validation pilot (for example, 6–12 paired observations) to verify logs, predictions, timing boundaries, and overhead; then, only if the pilot is sound and the user approves, run the predeclared formal sample count. The pilot is diagnostic validation, not a performance acceptance sample.

### 6. Verify correctness before interpreting timing

For every build and every measured run, preserve and verify:

- Full N=10,000 inference and batch=512.
- Model/image/label hashes.
- Prediction count, prediction hash, and accuracy.
- Source/build flags and executable SHA256.
- Device properties queried inside the actual infer process: device name, compute capability, SM count, visible memory, asyncEngineCount, runtime and driver version where available.
- All raw timings, return codes, stderr/stdout, and failed runs.

Do not use nvidia-smi empty output as proof that the device is absent. Record it as an unavailable/empty external query, and rely on the in-process CUDA runtime query where possible.

## Corrections / gaps to resolve

1. Confirm whether the exact historical Cohort B Fused executable can be recovered and hash-matched.
2. Inspect the actual Fused source/launch topology before deciding the stage instrumentation points.
3. Specify the CPU enqueue and completion-wait timing boundaries.
4. Specify whether the second time window doubles the formal sample count.
5. Quantify instrumentation overhead against the uninstrumented reference.
6. Keep the Dense+Argmax branch separate from this diagnostic.

## Recommendations

Proceed to a written, versioned diagnostic design only. The current proposal is not yet an implementation approval or H20-run authorization.

The design should state:
- exact reference source/binary identity or explicitly label a new reference build;
- exact source files and build flags for the diagnostic instrumentation;
- actual stream and kernel launch topology;
- timing boundaries and synchronization policy;
- pilot size, formal sample size, AB/BA randomization, and second-window purpose;
- correctness checks and pass/fail criteria;
- unique output directory, hash manifest, raw log retention, and rollback/no-touch rules.

## Approval boundary

This review does not authorize CUDA source edits, compilation on the H20 host, H20 experiment execution, changes to batch/warmup/stream/Graph/fusion, changes to inference_config.h, or finalization. The user remains the project owner and must explicitly approve the detailed plan before implementation or execution.

## Questions for Codex

1. Can the archived Cohort B Fused executable be recovered and matched against its recorded infer_sha256?
2. What is the exact kernel/stream topology of the Fused backend?
3. What precise timing API and synchronization points will be used for host enqueue, completion wait, full path, and each GPU stage?
4. What is the exact total number of measured processes across pilot, first formal window, and second window?
5. How will instrumentation perturbation be quantified without changing the historical baseline?
