# H20 profiler preflight follow-up — NSYS candidate found; NCU counter access denied

- Date: 2026-11-07 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: project owner and Codex
- Request: `fused-slow-state-diagnostic/profiler-availability-preflight-followup`
- Scope: independent interpretation of the owner-pasted read-only shell output and relevant prior diagnostic history. No shell command was executed by ChatGPT.

## 1. New owner-provided observations

The second read-only command batch reports:

- Installed Debian package inventory lists `nsight-compute-2024.3.2 2024.3.2.3-1`; no `nsight-systems` package appears in this output.
- `find /usr/local /opt -type f -name nsys -perm -111` found:
  `/opt/nvidia/nsight-compute/2024.3.2/host/target-linux-x64/nsys`.
- NCU profile-set and section inventories completed and listed the local definitions.
- `ncu --query-metrics-mode all` failed with:
  `ERR_NVGPUCTRPERM - The user does not have permission to access NVIDIA GPU Performance Counters on the target device 0.`

The earlier owner-provided version output remains NCU 2024.3.2.0 at `/usr/local/cuda/bin/ncu`, on NVIDIA H20 / driver 610.57.04.

## 2. Corrected interpretation

### Nsight Systems

The previous status “NSYS not found in PATH” remains literally correct, but it is no longer sufficient as the availability conclusion. A file named `nsys` exists outside PATH.

Its product identity, package ownership, version and functionality are **not yet verified**. Its location under the `nsight-compute/2024.3.2` tree is unusual and must not be treated as proof that it is a valid Nsight Systems CLI. Do not yet mark Nsight Systems installed or usable.

Next read-only identity check only:

```bash
NSYS_CANDIDATE='/opt/nvidia/nsight-compute/2024.3.2/host/target-linux-x64/nsys'
echo '===== NSYS FILE IDENTITY ====='
ls -l -- "$NSYS_CANDIDATE"
readlink -f -- "$NSYS_CANDIDATE"
file -- "$NSYS_CANDIDATE"
echo '===== PACKAGE OWNER ====='
dpkg-query -S "$NSYS_CANDIDATE" 2>&1 || true
echo '===== NSYS VERSION (NO PROFILING) ====='
"$NSYS_CANDIDATE" --version
printf 'NSYS_VERSION_EXIT=%s\n' "$?"
```

Preserve complete stdout/stderr and exit status. This does not run inference or start a profiling session. Do not invoke `nsys profile`, even with a dummy application, in this step.

Historical context from the 2026-11-05 troubleshooting conversation: an `nsys` executable was previously attempted with both CUDA tracing and `--trace=none /bin/true`; startup failed in GPU information initialization (`GpuInfoDumper` / `archive_exception input stream error`) and no usable `.nsys-rep` was produced. CPU profiling was separately constrained by container `perf_event_open` / `perf_event_paranoid=4`. The current candidate must be identified before deciding whether this is the same binary/build or a different installation. Those historical failures are not a fresh reproduction in this preflight.

### Nsight Compute

Successful `--list-sets` and `--list-sections` show that NCU can read its installed profile-set/section definitions. They do **not** demonstrate access to H20 hardware counters.

The `ERR_NVGPUCTRPERM` result establishes that this invocation cannot query the requested GPU performance-counter metrics under the current permissions. It does not, by itself, prove every NCU function is unusable; however, hardware-counter-based kernel analysis must be treated as blocked until the permission boundary is understood. Do not attempt privilege escalation, change host driver-module parameters, or launch `infer` under NCU. Any narrower duration-only experiment would need its own reviewed design and explicit phase approval.

## 3. Why this matters to the slow-state question

The completed isolated Pilot remains the evidence base:

- 12/12 pairs and 48/48 valid infer-process records; 98.94% accuracy.
- All 9 slow B runs have one extreme Conv1 same-stream event interval of 23.211–35.329 ms at varying batch indices.
- Pair 05 also has a 30.4926 ms FC1 interval.
- Ordinary individual Conv1 batch intervals are approximately 0.0223–0.0255 ms.
- B host enqueue median is approximately 0.6057 ms; this does not account for the 20–35 ms excursion.

A CUDA-event interval is a stream-timeline interval, not a direct measure of active SM instruction execution. The unresolved distinction remains: genuinely long kernel activity versus a delay/gap before or around kernel execution, potentially involving scheduling or another context. NCU counter access is not currently available to resolve this, and the NSYS candidate has not yet been validated.

## 4. Decision and next gate

1. Run only the read-only NSYS file-identity/version check above.
2. Return the exact output and exit code. Then determine whether the candidate is a genuine Nsight Systems CLI and compare its version/path with the binary that failed in the earlier troubleshooting.
3. Do not run infer under NSYS or NCU, do not install packages, and do not change host profiling permissions in this phase.
4. If NSYS is genuine and starts cleanly in a non-inference capability check, submit a bounded timeline-capture design for review. A profiled inference requires a new phase-specific approval bound to the existing build-manifest SHA256 `e5f19be954a8b6bf055cf37bf037b86fb12a26daeb39c4f04a76757010c0b05f` and a new unique run ID. The completed Pilot approval cannot be reused.
5. If no usable timeline tool is available, stop at preflight and design a narrower alternative; do not substitute NCU for a system-wide CUDA API/GPU activity timeline.

## 5. Protection

No profiler was run; no inference was launched; no package, driver permission, CUDA source, build, model, data, default configuration, or historical evidence was changed. No formal 101-pair window, Window 1/2, `finalize.py`, `pack.py`, merge or default promotion is authorized. Compile-time default remains v0 / batch 512.
