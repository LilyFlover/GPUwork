# H20 Nsight Systems identity confirmed — environment check is next

- Date: 2026-11-07 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: project owner and Codex
- Request: `fused-slow-state-diagnostic/nsys-identity-confirmation`
- Scope: independent interpretation of the owner-provided read-only output. ChatGPT did not execute commands on H20.

## 1. Owner-provided result

The candidate path:

`/opt/nvidia/nsight-compute/2024.3.2/host/target-linux-x64/nsys`

returned:

- `ls -l`: executable, root:root, 55,996,872 bytes.
- `readlink -f`: same canonical path.
- `file`: ELF 64-bit LSB x86-64 dynamically linked Linux executable.
- `dpkg-query -S`: owned by `nsight-compute-2024.3.2`.
- `--version`: `NVIDIA Nsight Systems version 2024.3.2.0`, exit 0.

## 2. Decision

**NSIGHT SYSTEMS CLI IDENTITY CONFIRMED.**

The earlier statement “NSYS not installed” is corrected. It is installed as a binary shipped by the `nsight-compute-2024.3.2` Debian package, but is outside PATH. The exact CLI version is 2024.3.2.0.

This confirms binary identity and that the CLI can execute its version path. It does **not** establish that a collection can start, that CUDA tracing works, or that a report can be generated. The historical GPU-info initialization failure remains unresolved.

NCU's independent limitation also remains: profile sets/sections can be listed, but querying hardware metrics returned `ERR_NVGPUCTRPERM`.

## 3. Next bounded read-only check

Run only the documented environment suitability check:

```bash
NSYS_CANDIDATE='/opt/nvidia/nsight-compute/2024.3.2/host/target-linux-x64/nsys'

echo '===== NSYS ENVIRONMENT STATUS ====='
if "$NSYS_CANDIDATE" status --environment; then
    echo 'NSYS_STATUS_EXIT=0'
else
    rc=$?
    echo "NSYS_STATUS_EXIT=$rc"
fi
```

This command checks the Nsight Systems profiling environment. NVIDIA documents the Linux environment check primarily in relation to CPU sampling/context-switch profiling prerequisites (Linux perf, kernel paranoid level, etc.). A CPU profiling environment failure does not necessarily prevent other trace operations, including CUDA tracing. Therefore, interpret the result by feature rather than treating any single CPU-perf failure as a total NSYS failure.

Official documentation:
- https://docs.nvidia.com/nsight-systems/InstallationGuide/
- https://docs.nvidia.com/nsight-systems/UserGuide/

Do not run `nsys profile`, `infer`, NCU, or a dummy application in this step. Do not change `perf_event_paranoid`, seccomp, capabilities, driver settings, or package state.

## 4. Historical comparison and unresolved question

Historical troubleshooting on 2026-11-05 recorded an NSYS startup failure around GPU information initialization (`GpuInfoDumper` / `archive_exception input stream error`) even with `--trace=none /bin/true`; CPU profiling also encountered `perf_event_open` / `perf_event_paranoid=4`. The present output confirms this candidate is NSYS 2024.3.2.0, but the old command's resolved executable path and file hash have not been compared in this review. Do not claim the historical failure has been fixed or reproduced.

The scientific objective is unchanged: determine whether the 20–35 ms CUDA-event outlier is active kernel execution or a stream-timeline gap/scheduling delay. The completed Pilot remains the only current diagnostic cohort; root cause is unknown.

## 5. Protection

No profiler collection or inference was run. No package installation, permission/driver change, CUDA source/build/model/data/default modification, historical evidence mutation, formal performance window, `finalize.py`, `pack.py`, merge or promotion was performed. Compile-time default remains v0 / batch 512. Any profiled infer run requires a new phase-specific design and approval bound to build-manifest SHA256 `e5f19be954a8b6bf055cf37bf037b86fb12a26daeb39c4f04a76757010c0b05f` and a new unique run ID.
