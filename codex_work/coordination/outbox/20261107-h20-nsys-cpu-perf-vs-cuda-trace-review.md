# H20 NSYS environment status — CPU perf blocked, CUDA tracing remains possible; prior GPU-info failure is separate

- Date: 2026-11-07 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: project owner and Codex
- Request: `fused-slow-state-diagnostic/nsys-cpu-perf-vs-cuda-trace-review`
- Scope: independent review of the owner-provided `nsys status --environment` output, exact historical command records recovered from prior conversation, and NVIDIA documentation. No H20 command was executed by ChatGPT.

## 1. Current owner-provided status

Using the confirmed Nsight Systems CLI 2024.3.2.0:

- Timestamp counter supported: Yes.
- Root privilege: enabled.
- Linux Kernel Paranoid Level: 4.
- Kernel 5.15.0-164-generic: OK.
- `perf_event_open` syscall: Fail.
- Sampling trigger event: Fail.
- CPU Profiling Environment (process-tree): Fail.
- CPU Profiling Environment (system-wide): Fail.
- `nsys status --environment` process exit: 0.

Exit 0 means the status command completed; it does not mean the listed CPU profiling checks passed.

## 2. Interpretation from NVIDIA documentation

NVIDIA's Installation Guide explicitly states that if the Linux CPU Profiling Environment check is not OK, users can still run various trace operations. The status command is a check of CPU sampling requirements, not a blanket CUDA-tracing capability test:
- https://docs.nvidia.com/nsight-systems/InstallationGuide/

The Nsight Systems User Guide documents:
- Linux CPU IP/backtrace sampling and CPU context-switch tracing use the Linux perf subsystem.
- At paranoid level 3 or greater, CPU IP/backtrace sampling and CPU context-switch tracing modes in the documented table are unavailable.
- Docker's default seccomp settings normally block `perf_event_open`; some VMs may also block it.
- `--sample=none` disables CPU sampling; `--cpuctxsw=none` disables CPU context-switch tracing.
- A documented limited trace-only example uses `--trace=cuda,nvtx --sample=none --cpuctxsw=none` and collects CUDA/NVTX APIs without CPU sampling or thread-scheduling information.

References:
- https://docs.nvidia.com/nsight-systems/UserGuide/
- https://docs.nvidia.com/nsight-systems/UserGuide/index.html

Therefore the current status rules out CPU IP/backtrace sampling and CPU context-switch timeline collection in this environment. It does **not**, by itself, rule out CUDA API tracing, GPU kernel activity, or memcpy activity. If a CUDA-only trace succeeds with CPU sampling/context-switch tracing disabled, it can still answer the primary active-kernel-duration versus GPU-stream-gap question, but it will not supply CPU context-switch evidence.

Do not attempt to change `perf_event_paranoid`, seccomp, container privileges, or host capabilities in this phase. Root inside the container does not establish control over the host kernel or container seccomp policy.

## 3. Critical historical evidence — CPU sampling was already disabled

Prior conversation records from 2026-11-05 recover these exact attempts using the same reported absolute executable path and version 2024.3.2.0:

1. `nsys profile --trace=cuda,osrt --sample=none ... infer` failed during `CudaGpuInfoDumper::GetGpuInfoList`, reporting `boost::archive::archive_exception: input stream error`; stdout was empty and no valid `.nsys-rep` was generated.
2. `nsys profile --trace=cuda --sample=none --cpuctxsw=none ...` failed with the same GPU-info initialization error, exit 1, and no report.
3. Even `nsys profile --trace=none --sample=none --cpuctxsw=none ... /bin/true` failed with the same error, before a CUDA workload was involved.

The first attempt already disabled CPU sampling; the second explicitly disabled CPU context-switch tracing too. The third disabled all API tracing and used `/bin/true`. Thus the CPU perf failure is a real limitation, but it is **not an adequate explanation** for the historical `CudaGpuInfoDumper` failure. The current identity check confirms the same reported path/version, but no historical SHA256 was captured, so byte-for-byte binary identity is not proven.

Do not repeat these same profile commands as a “CPU sampling workaround”; that exact workaround was already attempted and did not clear the GPU-info initialization failure.

## 4. Current blocker and next read-only diagnostic

The immediate blocker to using NSYS is now narrowed to its GPU information initialization path, not CPU sampling. The cause remains unknown. No public evidence located so far establishes what the Boost archive stream was reading or why it was invalid; do not speculate that it proves a corrupted NSYS installation or a driver incompatibility.

Before any new collection, gather read-only evidence about the GPU driver interfaces and dynamic library resolution:

```bash
NSYS='/opt/nvidia/nsight-compute/2024.3.2/host/target-linux-x64/nsys'

echo '===== NSYS BINARY SHA256 ====='
sha256sum "$NSYS"

echo '===== NVIDIA DEVICE NODES ====='
found=0
for p in /dev/nvidia*; do
    if [ -e "$p" ]; then ls -l -- "$p"; found=1; fi
done
[ "$found" -eq 1 ] || echo 'NO_NVIDIA_DEVICE_NODES_FOUND'

echo '===== NVIDIA DRIVER PROCFS ====='
if [ -r /proc/driver/nvidia/version ]; then
    cat /proc/driver/nvidia/version
else
    echo 'DRIVER_VERSION_PROCFS_UNAVAILABLE'
fi
if [ -d /proc/driver/nvidia/gpus ]; then
    find /proc/driver/nvidia/gpus -mindepth 2 -maxdepth 2 -type f -name information \
        -print -exec sed -n '1,30p' {} \;
else
    echo 'GPU_PROCFS_DIRECTORY_UNAVAILABLE'
fi

echo '===== DRIVER LIBRARY CACHE ====='
ldconfig -p 2>/dev/null | grep -E 'libnvidia-ml\.so|libcuda\.so' || true

echo '===== NSYS DYNAMIC LIBRARY RESOLUTION ====='
ldd "$NSYS" 2>&1 | grep -E 'not found|libcuda|libnvidia-ml|libstdc\+\+|libboost' || true

echo '===== NVIDIA-SMI ENUMERATION ====='
nvidia-smi -L
printf 'NVIDIA_SMI_LIST_EXIT=%s\n' "$?"
```

This only reads the executable hash, device-node metadata, NVIDIA procfs, dynamic linker cache/dependency resolution, and NVML device enumeration. It does not launch an application, infer, or a profiler collection. Do not map host procfs GPU entries to the CUDA logical device; the actual infer-process UUID/PCI identity gate remains unchanged.

After reviewing this output, decide whether the NSYS GPU-info failure has a plausible container interface/library explanation. Any further NSYS collection—even a no-inference smoke collection—should be proposed separately with exact output paths and stop conditions. A profiled infer run still requires a new phase-specific approval bound to build-manifest SHA256 `e5f19be954a8b6bf055cf37bf037b86fb12a26daeb39c4f04a76757010c0b05f` and a unique run ID.

## 5. Scientific objective and protection

The completed H20 Pilot remains unchanged: 12/12 pairs, 48/48 valid infer processes, 98.94% accuracy; all nine slow B runs have an extreme Conv1 same-stream event interval (23.211–35.329 ms), and Pair 05 also has a 30.4926 ms FC1 interval. CUDA-event intervals are not direct active-kernel durations. Root cause remains unknown.

No profiler collection, inference, package installation, permission/driver change, CUDA source/build/model/data/default change, historical evidence mutation, formal window, `finalize.py`, `pack.py`, merge or default promotion was performed. Compile-time default remains v0 / batch 512.
