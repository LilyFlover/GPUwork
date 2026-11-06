# Phase 1 Handoff — Triad-interleaved H20 benchmark (2026-11-06)

> Scope: the 36-run, batch-512 triad-interleaved experiment archived on 2026-11-06. This is a separate cohort from the earlier Codex Phase A review of fused/batch-1024 reliability runs. Do not merge their samples or statistics.

## 1. Executive summary

- 36 experiment runs: 12 rounds × 3 backends (v0, specialized, fused).
- Each measured run processes the full official MNIST test set: N=10,000, batch=512.
- Recorded accuracy is 9,894/10,000 = 98.94%; the 36 prediction files have one unique SHA256.
- Model, image, and label hashes are each consistent across the 36 runs.
- Each backend has one recorded executable SHA256 across its 12 runs.
- Archive integrity audit: 36/36 runs parsed, 0 errors, 15 metadata warnings.
- The dominant open issue is a two-state fused timing distribution: 7 fast observations and 5 slow observations.
- No CUDA source, model, dataset, default configuration, or archived experiment was changed during this audit.
- Current compile-time default remains v0 / batch 512. No finalization or acceptance workflow was run.

## 2. Archive and integrity

Remote archive:

/gemini/code/gpu-hw1-sync/archive/phase1-20261106/

Freeze output reported:

| Item | Reported result |
|---|---:|
| Triad files | 144 |
| V0 files | 22 |
| Archived files | 167 |
| Read-only | true |
| Manifest | OK |

The subsequent read-only inventory audit reported:

| Check | Result |
|---|---:|
| Manifest payload entries | 167 |
| Physical files including manifest and SHA256SUMS | 169 |
| SHA256SUMS entries | 168 |
| Manifest size + SHA256 checks | all passed |
| SHA256SUMS checks | all passed |
| Actual inventory vs manifest | exact match |
| Writable entries | 0 |

The archive is preserved as the source of truth for this cohort. The freeze summary's category counts are recorded as reported; this document does not infer the identity of any unclassified entry.

## 3. Experimental protocol

- Backends: v0, specialized, fused.
- Rounds: 01–12; each round contains one observation for each backend.
- Dataset: 10,000 official test samples.
- Batch: 512.
- Per run: one external process warmup, followed by one measured process.
- Inner inference warmup: 512 samples according to metrics.json timing_protocol.
- Each measured repeat processes the full dataset.
- GPU-path metric: h2d_forward_d2h_ms, measured by CUDA events around the complete H2D + forward/argmax + D2H path. It is not pure kernel time.
- process_ms is the whole infer subprocess wall time and includes process startup, CUDA initialization, model loading, warmup, inference, and output.

Each run's stderr contains two timing records: the external warmup process and the measured process. metrics.json batch_ms contains the measured sample for that run; do not average the two stderr records as if both were formal measurements.

## 4. Cross-run audit

The corrected audit reported:

~~~text
VALID RUNS: 36 / 36
ERRORS: 0
WARNINGS: 15
RESULT: PASS_WITH_METADATA_WARNINGS
~~~

Verified consistency:

- model_sha256: one unique value across all runs.
- images_sha256: one unique value across all runs.
- labels_sha256: one unique value across all runs.
- predictions_sha256: one unique value across all runs.
- infer_sha256: one unique recorded value within each backend.
- All 36 metrics/stdout JSON pairs matched.
- Measurement IDs, prediction counts/ranges, per-run timing arrays and corresponding stderr measured records passed the corrected checks.

### Metadata warnings and limits

The 15 warnings are metadata limitations, not observed data-integrity failures:

1. 12 per-run warnings: V0 metrics gpu field is empty.
2. V0's 24 raw stderr timing records omit device_name and warmup_samples. Its metrics timing_protocol still records inner_warmup_samples=512; the old stderr format does not independently prove that value.
3. V0 device identity is therefore not independently established by its own archived logs.
4. gpu_driver_query is empty for all 36 runs; historical driver metadata is unavailable.

Specialized and fused explicitly report NVIDIA H20 in their timing records and metrics. At audit time, nvidia-smi existed at /usr/bin/nvidia-smi but both -L and the CSV query returned exit code 0 with empty stdout and stderr. This does not prove that no GPU was present; it means this SSH environment did not expose usable nvidia-smi output.

Do not fill the V0 blanks with inferred H20 values. Preserve the distinction between explicit historical evidence and inference.

The manifest records a source_commit value, but this audit does not establish a byte-level mapping from that source commit to each recorded executable. Use per-backend infer_sha256 for within-cohort executable consistency; do not treat source_commit alone as proof of binary identity.

## 5. GPU-path performance

All values below are from the 12 measured observations per backend, in milliseconds.

| Backend | Mean | Median | Q1 | Q3 | IQR | Min | Max | SD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V0 | 90.3295 | 83.2768 | 82.5956 | 95.0901 | 12.4945 | 82.4065 | 114.6429 | 12.1515 |
| Specialized | 35.3692 | 29.1059 | 28.8001 | 36.7244 | 7.9243 | 28.5580 | 54.7156 | 11.2541 |
| Fused | 12.7401 | 2.1071 | 1.9711 | 26.8757 | 24.9046 | 1.9489 | 29.4185 | 13.2883 |

Fused's mean is much larger than its median because of the slow mode. Reporting only the median would hide a substantial reliability issue.

## 6. Process wall-time performance

| Backend | Mean (ms) | Median (ms) | Q1 (ms) | Q3 (ms) | IQR (ms) | Min (ms) | Max (ms) | SD (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V0 | 1817.6341 | 1818.2339 | 1806.0239 | 1828.0432 | 22.0192 | 1790.4696 | 1845.8966 | 17.4466 |
| Specialized | 1619.7929 | 1611.6342 | 1609.9001 | 1627.0460 | 17.1458 | 1601.5419 | 1656.1128 | 16.5135 |
| Fused | 1605.6890 | 1609.1238 | 1575.8354 | 1618.4238 | 42.5884 | 1560.1484 | 1665.4051 | 32.3540 |

The GPU-path speedup must not be presented as the same speedup for the complete process. For example, the ratio of V0 to Fused process medians is only about 1.13×, while their GPU-path overall medians differ by about 39.52×.

## 7. Paired speedups and statistical definitions

Pairing is by round number (R01 compares the three R01 observations, etc.).

| Comparison | Median of 12 paired ratios | Geometric mean of paired ratios | Min | Max |
|---|---:|---:|---:|---:|
| V0 / Specialized | 2.8787× | 2.6359× | 1.5150× | 3.9783× |
| Specialized / Fused | 14.2359× | 5.6790× | 0.9913× | 28.0752× |
| V0 / Fused | 42.1477× | 14.9694× | 2.8096× | 58.6224× |

The ratio of the overall V0 and Fused medians is approximately 39.52×. This is not the same statistic as the median of paired round-level ratios (42.1477×), nor the geometric mean of paired ratios (14.9694×). Always label which statistic is being reported.

### Round-level observations

| Round | V0 (ms) | Specialized (ms) | Fused (ms) | V0/Fused |
|---|---:|---:|---:|---:|
| R01 | 83.9571 | 28.8127 | 1.9720 | 42.575× |
| R02 | 114.6429 | 28.8172 | 1.9556 | 58.622× |
| R03 | 82.8948 | 54.7156 | 1.9489 | 42.534× |
| R04 | 82.5877 | 29.5000 | 26.8636 | 3.074× |
| R05 | 107.5889 | 31.0971 | 2.2297 | 48.253× |
| R06 | 82.5982 | 28.7623 | 26.9117 | 3.069× |
| R07 | 82.4065 | 28.5580 | 28.8095 | 2.860× |
| R08 | 90.9752 | 53.6602 | 26.8435 | 3.389× |
| R09 | 83.6587 | 28.6891 | 1.9751 | 42.356× |
| R10 | 82.6539 | 29.2238 | 29.4185 | 2.810× |
| R11 | 82.5556 | 53.6064 | 1.9684 | 41.939× |
| R12 | 107.4349 | 28.9880 | 1.9845 | 54.137× |

## 8. Fused's two observed performance states

Classification used for this descriptive split:

- Fast state: GPU-path time < 5 ms.
- Slow state: GPU-path time > 20 ms.
- No observation fell between 5 and 20 ms.

| State | Count | Share | Mean (ms) | Median (ms) |
|---|---:|---:|---:|---:|
| Fast (<5 ms) | 7/12 | 58.3% | 2.0049 | 1.9720 |
| Slow (>20 ms) | 5/12 | 41.7% | 27.7694 | 26.9117 |

The ratio of the two state means is about 13.85×. This is a descriptive bimodal pattern, not a root-cause diagnosis.

The two stderr timing records also show that this is not explained by a single universal first-process penalty. Examples from the inspected raw logs (first record = external warmup process; second = measured process):

| Round | First record (ms) | Measured record (ms) |
|---|---:|---:|
| R04 | 1.972 | 26.864 |
| R06 | 26.912 | 26.912 |
| R07 | 29.157 | 28.810 |
| R08 | 1.988 | 26.844 |
| R10 | 26.871 | 29.419 |
| R11 | 28.495 | 1.968 |
| R12 | 27.165 | 1.985 |

These observations rule out only the simplistic claim that every slow result is caused by the first process being cold. They do not identify whether the delay occurs in CPU enqueue, H2D, kernels, D2H, driver scheduling, or external GPU contention.

## 9. Interpretation and unresolved questions

Supported conclusions:

- Specialized is substantially faster than V0 in the GPU-path median for this batch-512 cohort.
- Fused has a very low fast-state latency, but 5/12 runs are in a much slower state.
- Fused's median alone is not a sufficient reliability summary.
- End-to-end process time improves far less than the GPU-path metric.
- The three backends produced identical predictions in this cohort.

Not established:

- That GPU sharing, virtualization, time slicing, power state, clock changes, CPU scheduling, or a particular driver behavior caused the slow mode.
- That H2D, kernel execution, or D2H is the specific source of the delay.
- That the 39.52× overall-median ratio is a stable guaranteed speedup.
- That the current default should change from v0/512.
- That this 12-run cohort is sufficient for final performance acceptance.

## 10. Next work

Do not run scripts/finalize.py yet. Do not change inference_config.h, CUDA source, model, data, original images, or the read-only archive.

Recommended next diagnostic, in a separate experiment directory:

1. Preserve the current archive and record the source, executable, model, image, and label hashes for the next run.
2. Add independent timing for CPU enqueue-loop duration and CUDA events around H2D, each kernel stage, and D2H; retain the existing full-path event as the primary comparable metric.
3. Query CUDA device properties from inside the actual infer process (for example, device name, compute capability, SM count, total visible memory, asyncEngineCount). Do not infer missing V0 metadata from other backends.
4. Capture only available, non-sensitive runtime state. nvidia-smi currently returns empty output in this SSH context, so do not build the diagnosis around it.
5. Use a predeclared run order and enough repetitions to estimate fast/slow-state probability and tail percentiles; retain every observation.
6. Change one factor at a time. Do not simultaneously change warmup, batch, streams, CUDA Graph, and kernel fusion.
7. Keep all new logs under a new run directory. Do not overwrite the current archive or previous Codex Phase A artifacts.

## 11. Relationship to earlier Codex work

The earlier review at [codex_work/phase_a_review/CODE_REVIEW.md](../phase_a_review/CODE_REVIEW.md) analyzes a different cohort: fused/batch-1024, including a 101-measurement reliability run. Its reported 101-run median is 1.61344004 ms, mean 9.50857317 ms, P95 27.7770882 ms, with 31/101 measurements above 20 ms.

The earlier [OPTIMIZATION_PLAN.md](../phase_a_review/OPTIMIZATION_PLAN.md) proposes Dense+Argmax fusion as a separate design and explicitly says implementation awaits user approval. That plan has not been superseded or implemented by this documentation update.

Do not pool the batch-512 triad-interleaved observations in this document with the batch-1024 101-run reliability data. They are different experimental cohorts and configurations.

## 12. Reproduction and access

Windows working directory used by the operator:

E:/0_Venus/GPU-H20-Sync/GPUwork

SSH alias: gemini (already configured by the user).

Remote archive path:

/gemini/code/gpu-hw1-sync/archive/phase1-20261106/

This document records the commands' reported results; it does not claim that GitHub Actions or this documentation-writing session reran the H20 experiments.
