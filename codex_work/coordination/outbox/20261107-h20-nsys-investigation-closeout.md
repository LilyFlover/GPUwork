# H20 Nsight Systems investigation — temporary closeout

- Date: 2026-11-07 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: project owner and Codex
- Request: `fused-slow-state-diagnostic/nsys-investigation-closeout`
- Decision: **PAUSE NSYS TROUBLESHOOTING. Root cause remains unknown. Do not run further profiler or environment diagnostics unless the owner reopens this work.**
- Evidence basis: prior NSYS reviews and the owner-provided final read-only transcript pasted on 2026-11-07. ChatGPT did not execute commands on H20.

## 1. Executive summary

The investigation established that NSYS 2024.3.2.0 is present and its binary identity is now pinned, the NVIDIA driver interface is visible, and `nvidia-smi -L` can enumerate one H20. However, NSYS repeatedly fails before the target application at `CudaGpuInfoDumper::GetGpuInfoList` with Boost `archive_exception: input stream error`, including historical attempts with CPU sampling/context-switch collection disabled and even with tracing disabled for `/bin/true`.

The final read-only transcript revealed a stronger environment-level lead: `ldd` output for **both NSYS and nvidia-smi** includes three absolute-path shared objects that are not in NSYS's `DT_NEEDED` list, while the printed `LD_PRELOAD` variable is unset:

- `/opt/orion/orion_runtime/gpu/cuda/libnccl_preload.so`
- `/opt/orion/orion_runtime/gpu/cuda/preloadrun.so`
- `/usr/lib/libra/preloadrun.so`

This is consistent with a global loader preload such as `/etc/ld.so.preload` or another runtime-level injection mechanism. It is a concrete and relevant lead, **not proof** that these libraries cause the NSYS failure. Their behavior and injection source were not inspected.

No additional investigation is recommended now. The owner explicitly chose to stop rather than spend more time chasing a profiling-tool startup issue.

## 2. Final read-only evidence

### NSYS identity and prior failure

- Executable: `/opt/nvidia/nsight-compute/2024.3.2/host/target-linux-x64/nsys`.
- SHA256: `6f6aaffb2742ff33587f403cbcd8d418009657f21a817fc9e80e0daae849aeff`.
- Reported version: 2024.3.2.0.
- Historical failure: `CudaGpuInfoDumper::GetGpuInfoList` / Boost `input stream error`; no valid `.nsys-rep` was produced.
- CPU profiling prerequisites separately fail: kernel `perf_event_paranoid=4`, `perf_event_open` Fail, CPU process-tree/system-wide profiling Fail. Historical trace attempts already used `--sample=none`, `--cpuctxsw=none`, and even `--trace=none ... /bin/true`; therefore CPU perf restrictions do not adequately explain the GPU-info startup failure.

### Driver and device visibility

- NVIDIA open kernel module: 610.57.04.
- `/proc/driver/nvidia/gpus` lists eight host H20 entries (minors 0–7) with host PCI locations and UUIDs.
- `nvidia-smi -L` exits 0 and lists one H20, UUID `GPU-56457adf-753e-a4f6-1a65-163f76a3611c`.
- `/dev/nvidia0..63` and control/UVM/modeset/capability nodes are present. This does not mean 64 physical GPUs are present.
- Environment: `NVIDIA_VISIBLE_DEVICES=` (set to an empty value in the transcript), `NVIDIA_DRIVER_CAPABILITIES=all`, `CUDA_VISIBLE_DEVICES` unset.
- The one-NVML-device versus multiple-host-procfs view was already documented in the earlier preflight/build review; it is not a newly discovered discrepancy. The completed Pilot's 48 actual infer-process records passed the required CUDA UUID and PCI identity availability gate. Do not substitute host procfs identity for process identity.

### Dynamic loader and driver libraries

- `LD_LIBRARY_PATH` contains `/opt/orion/orion_runtime/gpu/cuda` repeated four times, followed by `/opt/orion/orion_runtime/lib`, `/usr/lib64`, `/usr/lib`, `/usr/local/nvidia/lib`, and `/usr/local/nvidia/lib64`.
- `LD_PRELOAD` is unset, yet the same three Orion/Libra preload-like objects appear in the `ldd` output for both NSYS and nvidia-smi.
- NSYS `readelf -d` reports `RPATH=$ORIGIN` and ordinary `DT_NEEDED` entries for pthread, rt, dl, util, elf, z, m, gcc_s, libc and the loader. The three preload-like objects do not appear in this `DT_NEEDED` list.
- The linker cache output contains many CUDA toolkit libraries but no matching `libcuda.so` or `libnvidia-ml.so` entry. Nevertheless, matching driver-library files and symlinks exist under `/usr/lib/x86_64-linux-gnu` and `/lib/x86_64-linux-gnu`.
- Multiple user-space driver-library versions are present on disk: 560.35.05, 580.105.08 and 610.57.04; `/usr/local/cuda/compat/libcuda.so*` is also present. The actual library selected by each process at runtime was not established.
- The owner-pasted command transcript has some formatting corruption around the final shell command body. The returned sections clearly contain the observations above, but this is not a complete independently replayed command log.

## 3. Possible explanations — ranked by how directly the evidence points to them

These are hypotheses, not findings of root cause.

1. **Global/runtime loader injection or API interposition — strongest new lead.** The same three preload-like libraries appear in both executables' `ldd` output although `LD_PRELOAD` is unset and they are absent from NSYS's `DT_NEEDED` list. A global `/etc/ld.so.preload` entry or runtime injection is plausible. If these libraries interpose CUDA, driver, process, or filesystem APIs used during NSYS device discovery, they could affect its GPU-info initialization. Their actual exports and behavior are unknown.
2. **Container GPU visibility / namespace mapping.** Host procfs lists eight H20 devices while NVML lists one; `NVIDIA_VISIBLE_DEVICES` is an empty value. This may be intentional container assignment/filtering, but an NSYS device-enumeration edge case or mismatch between interfaces is possible. The same observation may also be entirely normal for the runtime's isolation model.
3. **User-mode driver-library selection or version mixing.** Several `libcuda`/`libnvidia-ml` versions and CUDA compatibility libraries coexist. The kernel module reports 610.57.04, but the exact user-space libraries loaded by NSYS were not captured. A stale or unexpected library selected through loader search order could cause an interface/ABI problem; no such mismatch has been demonstrated.
4. **NSYS 2024.3.2.0 internal GPU enumeration/serialization defect or driver-version interoperability issue.** The failure occurs inside `CudaGpuInfoDumper` and surfaces as a Boost archive input-stream error before the target program. A tool bug, unsupported edge case, or interaction with driver 610.57.04 is plausible. There is no evidence that proves the NSYS installation is corrupt or that the driver is incompatible.
5. **Container capabilities, device permissions, or security policy.** Some NVIDIA capability device nodes have restrictive permissions, and root inside the container does not imply host-level privilege. This may restrict profiling features, but the available evidence does not show it caused the GPU-info archive error. Basic NVML enumeration and the completed inference Pilot both succeeded.
6. **CPU perf restriction.** This is confirmed and prevents CPU IP sampling/context-switch profiling in this environment. It is a separate limitation, not an adequate explanation for the GPU-info startup failure because the failing commands already disabled those features.

## 4. What this does and does not establish

Established:
- The NSYS startup blocker is reproducible in the recorded attempts and occurs before the target workload.
- The current environment has unusual loader/runtime characteristics worth recording, especially the three extra preload-like objects.
- Basic NVIDIA visibility and actual inference-process identity were sufficient for the completed Pilot.

Not established:
- Which of the hypotheses above caused the Boost archive error.
- Which exact `libcuda` or `libnvidia-ml` binary NSYS loaded.
- Whether the three preload-like objects actually intercept an API used by NSYS.
- Whether NSYS would work in a clean container/host environment.
- Whether the fused slow-state intervals are active kernel execution, GPU scheduling gaps, device contention, or another cause.

**Important separation:** failure to start NSYS blocks this particular profiling route; it does not invalidate the completed inference measurements and does not itself explain the fused slow-state performance anomaly.

## 5. Project decision and preservation

- Mark NSYS environment troubleshooting **paused/closed for now**, with root cause explicitly unresolved.
- Do not run more NSYS profile attempts, additional library experiments, package installs, environment edits, permission changes, driver changes, or container privilege changes in this phase.
- Do not delete or alter any existing NSYS logs, Pilot records, build artifacts, original model/data/images, historical runs or archives.
- The isolated Pilot remains valid for feasibility: 12/12 pairs, 48/48 valid processes, 98.94% accuracy, with batch-localized slow-state intervals. All nine slow B runs have an extreme Conv1 interval; Pair 05 also has an FC1 anomaly. Event intervals do not prove active kernel duration. Root cause of the performance anomaly remains unknown.
- Keep compile-time default at v0 / batch 512. No `finalize.py`, `pack.py`, formal performance window, merge, or promotion.
- Reopen only if the owner later decides profiler-based diagnosis is worth the cost and authorizes a new, bounded task. If reopened, the first useful read-only check would be to identify the source of the preload injection and the exact runtime-loaded driver libraries; no environment changes should be made without a separate review.

**Final disposition: NSYS troubleshooting paused; no root cause claimed; project baseline and all evidence preserved.**
