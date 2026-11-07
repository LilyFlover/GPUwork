# Independent H20 Pilot review — batch-level localization of slow-state intervals

- Date: 2026-11-07 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: project owner and Codex
- Request: `fused-slow-state-diagnostic/post-pilot-batch-review`
- Pilot: `pilot-h20diag-20261107-01-r01`
- Source implementation: `657ddbceb54780c87ac49da7dedf53e5045807fc`
- Build ID: `h20diag-20261107-01`
- Build-manifest SHA256: `e5f19be954a8b6bf055cf37bf037b86fb12a26daeb39c4f04a76757010c0b05f`
- Pilot evidence archive: Pull operation `op-20261107t132730z-4952ccbe250a4c0cbe175ec8d518f4fa`; ZIP SHA256 `45b719874e4df07e0f589f622a2bdd9293cd82f974f5b5e4ce1962e7b72e6b37`; 104 ZIP entries including the checksum inventory, 103 evidence files. Owner-returned verification reported ZIP CRC and all internal SHA256 entries PASS.
- Review basis: the owner-provided Pilot summary and the per-batch B-stage extraction pasted in the conversation. This review independently interprets those records and the frozen source; it does not claim to have re-downloaded/re-extracted the Windows archive in this turn.

## 1. Verdict

**PILOT VALID FOR FEASIBILITY; STRONG BATCH-LOCALIZED TIMING ANOMALY OBSERVED; ROOT CAUSE UNRESOLVED.**

The 12-pair Pilot completed with 48/48 valid processes, 12/12 complete pairs, one prediction hash, 9,894/10,000 correct predictions, and consistent in-process H20 identity (CC 9.0, 78 SM, UUID and PCI bus ID available). No inference correctness regression was observed in this cohort.

The most important new result is that B's slow full-path measurements are not caused by a uniform slowdown across all Conv1 batches. They are dominated by one or a small number of extreme batch-stage intervals.

## 2. Batch-level findings

B has 3 fast and 9 slow measured runs; no middle state. All nine slow B runs contain at least one extreme `conv1_relu_pool` interval:

| Pair | State | Conv1 outlier batch | Conv1 interval (ms) |
|---:|:---:|---:|---:|
| 02 | FS | 18 | 28.6223 |
| 03 | FS | 17 | 23.2110 |
| 04 | SS | 13 | 24.7926 |
| 05 | SS | 19 | 35.3288 |
| 06 | FS | 14 | 24.9007 |
| 08 | FS | 15 | 24.0623 |
| 09 | FS | 17 | 26.2841 |
| 11 | FS | 18 | 24.8502 |
| 12 | SS | 16 | 24.7266 |

Across the 12 B runs, each run's median individual Conv1 batch interval is tightly grouped between 0.0223 and 0.0255 ms. The 23.211–35.329 ms outliers are therefore roughly three orders of magnitude above the ordinary per-batch interval.

Important statistical clarification: the previously reported 25.399 ms Conv1 median is the median across 12 **per-run sums of 20 Conv1 intervals**, not the median execution interval of one Conv1 batch. Likewise, the earlier 0.2482 ms FC1 median is a median of per-run sums, whereas the ordinary individual FC1 batch interval is about 0.0123–0.0124 ms. Reports must keep these aggregation levels explicit.

Eight of the nine slow B runs also show an elevated Conv1 interval in the immediately preceding batch (0.2106–0.3050 ms), before the main 23–29 ms spike. Pair 05 is more complex: Conv1 batch 02 is 1.7671 ms, batch 04 is 0.3751 ms, and batch 19 is 35.3288 ms.

Pair 05 contains an additional independent-looking anomaly: FC1 batch 12 is 30.4926 ms while the ordinary individual FC1 batch interval is around 0.0124 ms. This contributes to the 70.5588 ms full-path result together with Conv1 batch 19 and the smaller Conv1 excursions. This shows that the anomaly is not exclusive to Conv1.

B's three fast runs (Pairs 01, 07, 10) have no comparable extreme stage interval. The 3×3 paired state matrix remains: A:F/B:F=3, A:F/B:S=6, A:S/B:S=3, all other cells zero. A also has three slow runs, but A has no per-stage event instrumentation, so its slow intervals cannot be batch-localized from this Pilot.

## 3. Source and measurement interpretation

The frozen diagnostic source confirms:
- Each batch launches one `fused_conv_pool<1,28,8,1,true>` Conv1 kernel.
- The full batches use the same grid shape; only the final tail batch has size 272 rather than 512.
- The Conv1 kernel has fixed loop structure for valid threads and no data-dependent early-exit based on image values.
- FC1 is also one kernel launch per batch.
- B records an event after H2D and another after each stage launch; the Conv1 interval is the same-stream event interval surrounding the Conv1 launch. The driver later calls `cudaEventElapsedTime` on those pairs.

Outliers occur at full-batch indices 13–18 as well as the tail batch 19 in Pair 05. They are not confined to the tail batch or one fixed batch index. The fixed-work kernel structure and the additional FC1 outlier make a data-content-specific Conv1 workload explanation less compelling, but do not mathematically exclude memory/hardware effects.

**A CUDA event interval is not a direct measurement of kernel active execution time.** It can include time in the stream timeline before/during the kernel, including GPU scheduling delays or interference. The host enqueue measurements remain tightly grouped (A median 0.3378 ms; B median 0.6057 ms), while B completion wait expands to a median 26.8158 ms. This weakens a simple explanation based on the total host enqueue phase becoming 25 ms longer, but does not prove a particular GPU-side cause.

The stage sums plus residual reconcile with the full-path event interval (e.g. Pair 05: 70.4946 + 0.0642 = 70.5588 ms). This supports the internal timing arithmetic; it does not establish which portion was active kernel execution versus a scheduling gap.

## 4. Updated interpretation

Evidence-supported:
1. The two-state behavior reproduced on this new isolated build.
2. B's slow state is dominated by one or a few extreme same-stream stage intervals, not a uniform 20-batch Conv1 slowdown.
3. All nine slow B runs have an extreme Conv1 interval; Pair 05 additionally has an extreme FC1 interval.
4. The anomalous batch index varies and includes ordinary full batches.
5. The aggregate enqueue duration is stable relative to the 20–35 ms excursions.

Plausible but unproven:
- GPU context scheduling/preemption or another workload sharing the device;
- transient driver/device execution stalls;
- a hardware clock/power/thermal state transition;
- event-interval attribution of a gap to the stage whose event pair surrounds it.

Not established:
- that the Conv1 or FC1 kernel's active instruction execution itself takes 20–35 ms;
- that another process, power management, clocks, thermals, or the driver is the root cause;
- any causal effect of B's event instrumentation. A also has slow full-path runs, but the A/B protocol has variant-specific external warmups and B-only stage events, so the observed A/B state matrix is not a clean isolated instrumentation experiment.

## 5. Recommended next experiment — timeline capture, not a formal performance window

Do not start Window 1/2, the 101-pair runs, finalization, or default promotion from this Pilot.

Recommended bounded next step:
1. First perform a read-only preflight for Nsight Systems availability/version and supported GPU telemetry query fields. No inference process is launched in this preflight.
2. If an appropriate Nsight Systems build is already available, design a new, separately approved diagnostic phase using the exact frozen A/B binaries and original assets. Capture CUDA API calls and GPU kernel activity timeline; add GPU clock, power, temperature, utilization and throttle telemetry where supported. Keep each infer process fresh and preserve raw trace, stdout/stderr, exit status, predictions, and hashes.
3. Treat profiler runs as diagnostic, not as accepted performance measurements: profiling may perturb timing. The key question is whether the 20–35 ms CUDA-event interval corresponds to an actually long kernel activity, a gap before kernel start, or interference/another context on the GPU timeline.
4. Pre-register run count/order, output directory, timeouts, environment and stop conditions; retain all slow/fast runs and do not retry failed slots.
5. If Nsight Systems is absent or cannot expose the needed GPU timeline, stop at preflight and submit an alternate measurement design. Do not install packages, change CUDA source, or relax identity/schema gates without review.

This is a new phase and is not covered by the completed Pilot approval. It requires a new phase-specific approval bound to the existing build manifest and a new unique run ID before any profiled inference is launched.

## 6. Protection and next status

No source, model, data, default configuration, historical archive, or original result asset was changed. The existing Pilot remains complete and awaiting review. The compile-time default remains v0/batch 512. No Window 1/2, `finalize.py`, `pack.py`, merge, or promotion was performed.

**Next action:** owner may authorize the read-only Nsight/telemetry availability preflight. After its result, submit the minimal timeline-capture design for explicit review/phase approval.
