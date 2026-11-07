# H20 profiler availability preflight — Nsight Systems not on PATH; Nsight Compute present

- Date: 2026-11-07 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: project owner and Codex
- Request: `fused-slow-state-diagnostic/profiler-availability-preflight`
- Scope: read-only interpretation of the owner's shell output; no remote command was executed by ChatGPT.

## 1. Observed environment

Owner-provided output:

- `command -v nsys`: no executable found in PATH (`NSYS_NOT_INSTALLED`). This does not yet prove that no Nsight Systems package/binary exists outside PATH.
- `ncu`: `/usr/local/cuda/bin/ncu`, NVIDIA Nsight Compute CLI 2024.3.2.0 (build 34861637).
- GPU: NVIDIA H20; driver 610.57.04.
- One instantaneous `nvidia-smi` snapshot: PCI bus ID N/A; P-State N/A; SM clock 1380 MHz; memory clock 1380 MHz; GPU and memory utilization 0%; power 250.00 W; temperature 31°C.

## 2. Interpretation and limits

1. Nsight Systems is not currently callable by name from this shell. Check installed packages and standard install locations before concluding it is absent; do not install it in this phase.
2. Nsight Compute is available, but it is a kernel profiler, not a substitute for a system-wide CUDA API/GPU activity timeline. NVIDIA's CLI guide documents kernel selection, metric/section collection, and launch filtering; NVIDIA's transition guidance explicitly assigns GPU/API tracing to Nsight Systems rather than Nsight Compute:
   - https://docs.nvidia.com/nsight-compute/NsightComputeCli/index.html
   - https://docs.nvidia.com/cuda/archive/10.1/nsight-compute/docs/NsightComputeCli/index.html
3. NCU may be useful later as a separately approved kernel-level diagnostic to compare profiled kernel duration/metrics, but its instrumentation/replay can perturb the execution. It cannot by itself establish whether a 20–35 ms CUDA-event interval was a pre-kernel stream gap, context scheduling delay, or other GPU activity. Do not launch the inference binary under NCU yet.
4. The telemetry is a single idle-time snapshot, not synchronized with any slow inference interval. It cannot establish thermal, clock, power, or contention behavior during an outlier. A 250 W reading alone is not evidence of a fault.
5. `nvidia-smi` returning PCI bus ID N/A is a host telemetry limitation in this output. It does not invalidate the prior Pilot's actual infer-process identity: all 48 Pilot process records reported the same H20/CC 9.0 and CUDA UUID plus PCI identity available. Do not weaken the runtime identity gate.

## 3. Recommended next read-only preflight

Run only package/binary discovery and NCU capability inventory:

```bash
echo '===== INSTALLED NSIGHT PACKAGES ====='
dpkg-query -W -f='${binary:Package}\t${Version}\n' 'nsight-systems*' 'nsight-compute*' 2>/dev/null || true

echo '===== NSYS BINARIES OUTSIDE PATH ====='
find /usr/local /opt -type f -name nsys -perm -111 -print 2>/dev/null

echo '===== NCU PROFILE SETS ====='
ncu --list-sets

echo '===== NCU SECTIONS ====='
ncu --list-sections

echo '===== NCU AVAILABLE METRICS ====='
ncu --query-metrics-mode all
```

These commands inspect package/binary/tool metadata only. They do not install packages, launch inference, profile kernels, modify source, or change device configuration. Preserve complete stdout/stderr and exit codes.

If Nsight Systems is found, record its exact path and version and stop for a timeline-capture design review. If it is genuinely absent, return the NCU capability inventory; decide whether a tightly scoped NCU kernel-duration diagnostic plus time-series `nvidia-smi dmon` could answer a narrower question. Any profiled inference requires a new phase-specific review and owner approval bound to the existing build manifest, with a new run ID. The completed Pilot approval cannot be reused.

## 4. Project protection

No CUDA source, build, model, data, inference, profiler run, package installation, default configuration, or historical archive was touched. No formal 101-pair window is authorized. Default remains v0/batch 512.
