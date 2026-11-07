# H20 NSYS driver-interface preflight — container/host GPU views and dynamic loader need careful separation

- Date: 2026-11-07 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: project owner and Codex
- Request: `fused-slow-state-diagnostic/nsys-driver-interface-preflight`
- Scope: independent interpretation of the owner-provided read-only shell output and cross-check against existing Pilot preflight/build-review records. ChatGPT did not execute commands on H20.

## 1. Owner-provided observations

### NSYS binary identity

- Path: `/opt/nvidia/nsight-compute/2024.3.2/host/target-linux-x64/nsys`
- SHA256: `6f6aaffb2742ff33587f403cbcd8d418009657f21a817fc9e80e0daae849aeff`

### Device nodes

- `/dev/nvidia0` through `/dev/nvidia63` are present as character devices with major 195 and minors 0–63.
- `/dev/nvidiactl`, `/dev/nvidia-uvm`, `/dev/nvidia-uvm-tools`, and `/dev/nvidia-modeset` are present.
- Several `/dev/nvidia-cap*` nodes are present with major 505; the listed capability nodes have restrictive mode bits.
- This node inventory does **not** mean that 64 physical GPUs are present or visible to CUDA.

### Driver procfs

- `/proc/driver/nvidia/version` is readable and reports NVIDIA open kernel module 610.57.04.
- `/proc/driver/nvidia/gpus` exposes eight H20 host entries, Device Minor 0–7, each with a PCI location and UUID; all report `GPU Excluded: No`.

### NVML enumeration

- `nvidia-smi -L` exits 0 and reports one H20:
  `GPU-56457adf-753e-a4f6-1a65-163f76a3611c`.

### Dynamic libraries

- The filtered `ldconfig -p` output contains no `libnvidia-ml.so` or `libcuda.so` lines.
- The filtered `ldd "$NSYS"` output contains no matching lines for the selected patterns (`not found`, `libcuda`, `libnvidia-ml`, `libstdc++`, `libboost`).
- Because only grep-filtered output was returned, the complete dependency list, RPATH/RUNPATH, and actual runtime library search path are not yet known.

## 2. Cross-check against existing project evidence

The single NVML-visible UUID and its difference from the host procfs UUID list are **not a newly discovered discrepancy**. The 2026-11-07 post-build capture handoff and build-evidence review already recorded:
- `nvidia-smi -L` reports one H20 with UUID `GPU-56457adf-753e-a4f6-1a65-163f76a3611c`.
- Host-level `/proc/driver/nvidia/gpus` exposes multiple H20 entries with different UUIDs.
- Host-level procfs identities must not be substituted for actual infer-process CUDA identity.

The completed Pilot independently passed its strict actual-process identity gate: all 48 infer-process records reported H20 / CC 9.0 and had CUDA UUID plus PCI identity available. The summaries currently available to this review do not print each exact process UUID, so this review does not claim that the Pilot UUID equals the current `nvidia-smi -L` UUID. If the exact archived process metadata is available in a later review, compare it directly; do not infer equality.

Interpretation:
- The driver procfs and device nodes are visible in this container.
- NVML enumeration works at least enough for `nvidia-smi -L` to return one device.
- Host procfs and container-visible NVML enumeration expose different device views. Container/device namespace filtering or another virtualization/runtime mapping is plausible, but the exact mechanism is not established.
- The empty filtered linker-cache output is not proof that NVML/CUDA libraries are absent: `nvidia-smi -L` works. Libraries may be resolved through another search path, a package-private path, or a different linkage arrangement.
- The empty filtered `ldd` output is not proof of successful full dependency resolution; it only means none of the selected matching lines were printed. NSYS may also load some driver interfaces dynamically.
- None of these observations alone explains the historical `CudaGpuInfoDumper::GetGpuInfoList` / Boost `input stream error`.

## 3. Next read-only check

Collect complete executable/linker information and the container visibility environment. Do not run a profiler or inference:

```bash
NSYS='/opt/nvidia/nsight-compute/2024.3.2/host/target-linux-x64/nsys'
NSMI="$(command -v nvidia-smi 2>/dev/null || true)"

echo '===== EXECUTABLE PATHS ====='
printf 'NSYS=%s\n' "$NSYS"
printf 'NVIDIA_SMI=%s\n' "$NSMI"
readlink -f -- "$NSYS"
if [ -n "$NSMI" ]; then readlink -f -- "$NSMI"; fi
file -- "$NSYS"
if [ -n "$NSMI" ]; then file -- "$NSMI"; fi

echo '===== LINKER / GPU VISIBILITY ENVIRONMENT ====='
printf 'LD_LIBRARY_PATH=%s\n' "${LD_LIBRARY_PATH-<unset>}"
printf 'LD_PRELOAD=%s\n' "${LD_PRELOAD-<unset>}"
printf 'NVIDIA_VISIBLE_DEVICES=%s\n' "${NVIDIA_VISIBLE_DEVICES-<unset>}"
printf 'NVIDIA_DRIVER_CAPABILITIES=%s\n' "${NVIDIA_DRIVER_CAPABILITIES-<unset>}"
printf 'CUDA_VISIBLE_DEVICES=%s\n' "${CUDA_VISIBLE_DEVICES-<unset>}"

echo '===== NSYS FULL LDD ====='
ldd "$NSYS" 2>&1

echo '===== NVIDIA-SMI FULL LDD ====='
if [ -n "$NSMI" ]; then ldd "$NSMI" 2>&1; fi

echo '===== NSYS DYNAMIC TAGS ====='
if command -v readelf >/dev/null 2>&1; then
    readelf -d "$NSYS" 2>&1 | grep -E 'NEEDED|RPATH|RUNPATH' || true
else
    echo 'READELF_NOT_INSTALLED'
fi

echo '===== NVIDIA LIBRARY CACHE ====='
ldconfig -p 2>/dev/null | grep -iE 'nvidia|cuda' || echo 'NO_MATCHING_LINKER_CACHE_ENTRIES'

echo '===== LIBRARY FILES IN COMMON LOCATIONS ====='
for d in /usr/lib/x86_64-linux-gnu /lib/x86_64-linux-gnu \
         /usr/local/cuda/compat /usr/local/cuda/lib64 \
         /usr/local/nvidia/lib /usr/local/nvidia/lib64 /opt/nvidia; do
    if [ -d "$d" ]; then
        find "$d" -maxdepth 4 \( -type f -o -type l \) \
            \( -name 'libnvidia-ml.so*' -o -name 'libcuda.so*' \) -print 2>/dev/null
    fi
done
```

This reads executable metadata, environment-variable values, dynamic dependency resolution, linker tags/cache and candidate library paths. It does not execute inference, start a profiler collection, install packages, or alter permissions. Preserve full output and exit codes.

## 4. Decision gate

- If `nvidia-smi` resolves NVML from a nonstandard path while NSYS has no corresponding search path, that becomes a concrete loader-path hypothesis to test in a separately reviewed, non-mutating way.
- If both resolve expected libraries, the GPU-info archive failure remains unexplained; do not invent a driver or library cause.
- If container visibility variables indicate a single assigned device, that may explain why NVML lists one H20 while host procfs lists eight, but it does not by itself prove the NSYS failure cause.
- Do not alter `LD_LIBRARY_PATH`, symlinks, library files, device nodes, seccomp, `perf_event_paranoid`, driver settings, or container privileges in this preflight.
- Do not repeat the previously failed `nsys profile` attempts. Any new no-inference smoke collection needs a separate bounded proposal and approval; a profiled infer run requires its own phase-specific approval and unique run ID.

## 5. Protection and current scientific status

The Pilot remains complete and unchanged: 12/12 pairs, 48/48 valid infer processes, 98.94% accuracy; all nine slow B runs have extreme Conv1 stage intervals, with an additional FC1 anomaly in Pair 05. Event intervals still do not prove active kernel duration. Root cause remains unknown.

No profiler collection, inference, package installation, permission/driver change, CUDA source/build/model/data/default change, historical evidence mutation, formal window, `finalize.py`, `pack.py`, merge or promotion was performed. Compile-time default remains v0 / batch 512.
