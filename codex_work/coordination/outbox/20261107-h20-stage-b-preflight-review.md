# ChatGPT 独立审查：H20 Stage B 工具链预检输出

- Date: 2026-11-07 (Asia/Shanghai)
- Request ID: `fused-slow-state-diagnostic/validation-build-h20-pilot`
- Reviewed source commit: `657ddbceb54780c87ac49da7dedf53e5045807fc`
- Expected remote manifest SHA256: `600608f4b4478a068bd551299a88834e375cdf8887a3790b9c1ca90e97ee64d4`
- H20 staging operation: `op-20261107t061841z-30ccda5012aa43aabb4e09223ad6cc21`
- Build ID reserved by preflight handoff: `h20diag-20261107-01`
- Evidence directory: `/gemini/code/gpu-hw1-sync/incoming/op-20261107t061841z-30ccda5012aa43aabb4e09223ad6cc21/source/stage-b-evidence-h20diag-20261107-01`
- Evidence basis: owner-supplied terminal transcript attached in the ChatGPT conversation; this review did not access the Windows machine or H20 directly.

## 1. Review verdict

**Toolchain version and architecture checks: PASS. Stage B preflight evidence: SUPPLEMENT REQUIRED. Configure/build is not yet released by this review.**

The transcript establishes:
- Ubuntu 22.04.5 LTS, x86_64; kernel `5.15.0-164-generic`.
- CMake 3.22.1 (meets the >=3.22.1 floor).
- NVIDIA NVCC / CUDA Toolkit 12.6.85 (meets the required 12.6.x series).
- Host compiler GCC 11.4.0. NVIDIA's CUDA 12.6 Linux installation guide lists x86_64 GCC 6.x–13.2 as supported; GCC 11.4 is within that major-version range.
- `nvcc --list-gpu-arch` contains `compute_90`; `--list-gpu-code` contains `sm_90`.
- `nvidia-smi` reports NVIDIA H20 and driver 610.57.04.
- All displayed preflight command exit codes are zero; the script prints `BUNDLE_IDENTITY=PASS`, `GPU_IDENTITY=H20_REPORTED`, and `PREFLIGHT_FAILURES=0`.

This is a toolchain preflight record, not a configure/build result and not an actual CUDA inference-process device-property record.

## 2. NVIDIA compatibility reference and OS qualification caveat

Official NVIDIA CUDA 12.6 Linux guide:
https://docs.nvidia.com/cuda/archive/12.6.0/cuda-installation-guide-linux/index.html

The guide's x86_64 host-compiler table lists GCC 6.x–13.2. GCC 11.4.0 therefore satisfies the documented NVCC host-compiler version range.

The same archived CUDA 12.6.0 guide's native distribution table lists Ubuntu 22.04.z only through z <= 4, with a qualified kernel/default-GCC tuple shown as 6.5.0-27 / 12.3.0. The supplied environment reports Ubuntu 22.04.5 with kernel 5.15.0-164 and GCC 11.4.0. The guide's broader OS policy names Ubuntu 22.04.x, but the exact 22.04.5/container-kernel tuple is not the tuple explicitly shown in that native qualification table. This is recorded as a platform qualification caveat, not silently represented as an exact table match. It does not change the separate finding that GCC 11.4 is inside CUDA 12.6's host-compiler range.

CUDA 12.6 GA's documented minimum Linux x86_64 driver is 560.28.03; the transcript reports 610.57.04. This is above that minimum, subject to the usual distinction between the reported driver and the CUDA device actually selected by a process.

## 3. Device identity is reported but not reconciled

The terminal transcript contains materially different visibility views:

- `nvidia-smi -L`: one visible GPU 0, NVIDIA H20, UUID `GPU-56457adf-753e-a4f6-1a65-163f76a3611c`.
- `nvidia-smi --query-gpu`: the same UUID, PCI bus ID `[N/A]`, driver 610.57.04.
- `/proc/driver/nvidia/gpus/*/information`: eight H20 entries. The first is BDF `0000:19:00.0`, UUID `GPU-80723d08-8d5d-6081-1bb8-ace50ce2c7cb`; the other seven also have distinct UUID/BDF pairs.
- Thus the nvidia-smi UUID does not match the UUID shown for the first /proc device, and nvidia-smi does not provide a PCI bus ID. The transcript also lists many `/dev/nvidia*` nodes.

This may reflect container/device namespace or virtualization behavior, but the transcript alone does not establish the mapping. Do not infer that the nvidia-smi UUID belongs to BDF 19:00.0, or that a /proc ordinal is the CUDA ordinal. The preflight's `GPU_IDENTITY=H20_REPORTED` is produced by a string-presence check; it is not a UUID/PCI mapping validation.

The host reports H20 hardware, but the actual CUDA ordinal, compute capability, UUID and PCI bus ID remain to be recorded by the actual diagnostic infer process. The already-approved Pilot policy requires UUID and PCI identity to be available; if the actual process cannot provide either, the Pilot must fail closed. This identity ambiguity does not by itself prove the compiler toolchain is invalid, but it must remain explicit in the build and Pilot review.

## 4. Source-upload gate: what the transcript proves and what remains to expose

The script:
- matched the actual remote `manifest.json` SHA256 against the expected value above;
- checked manifest commit `657ddb...`, branch `codex/fused-diagnostic-runtime-20261106`, profile `fused-diagnostic-v2.1`, pinned-commit selection mode and 53 manifest entries;
- checked the corresponding COMPLETE commit/profile/file_count fields;
- ran `sha256sum -c FDR04_TAIL_GUARD_SHA256SUMS` under `set -e`, and continued to the final preflight output, so the command did not abort.

The transcript does not display the saved `paths.txt`, `bundle_hashes.txt`, per-file source-hash output, or full `COMPLETE.json`. It also does not expose the full COMPLETE-to-manifest/ZIP hash comparison in the manually run check. The sync helper's remote finish path is designed to verify the entire ZIP payload, extracted inventory, and hashes before writing COMPLETE, but the current conversation evidence does not include the resulting COMPLETE fields for independent comparison.

Before configure, return the following read-only evidence from the existing evidence/source directories:
1. `preflight/paths.txt`, `preflight/bundle_hashes.txt`, `preflight/source_hashes.stdout`, and `preflight/source_hashes.stderr`.
2. Full `COMPLETE.json` and the manifest's operation ID, zip descriptor, manifest descriptor, source_selection and file inventory count.
3. A read-only check that COMPLETE's manifest size/SHA match the actual manifest, COMPLETE's zip descriptor matches manifest.zip and the actual staged source.zip, and the extracted source directory has exactly the manifest's 53 paths with matching sizes/SHA256.
4. Actual resolved absolute paths for CMake, NVCC and GCC from `paths.txt`, for the build manifest and compiler descriptors.

Do not alter or regenerate the source bundle, source hashes, or existing evidence directory.

## 5. Not performed

No CMake configure/generate, compiler identification by CMake, compilation, linking, executable launch, `infer --help`, CUDA runtime query, Pilot, Window 1/2, profiler, finalize.py, pack.py, default/config/model/data change, or historical-asset mutation is evidenced by this transcript. The build directory `diagnostics/fused_slow_state_v2_1/build-h20diag-20261107-01` must still be treated as unused unless a later returned record proves otherwise.

## 6. Next gate

After the read-only source/COMPLETE evidence is returned and reviewed, the existing owner authorization may be used for the exact isolated Release configure/build described in the task handoff, provided the approved absolute compiler paths and official host-compiler reference are recorded. Preserve the current evidence directory and use only the reserved fresh build ID if the build path remains absent. Any configure/build failure must be retained; do not retry in that directory or modify the diagnostic source.

After build evidence returns, ChatGPT must independently review the actual CMake cache, compile/link commands, compiler metadata, architecture evidence, toolchain attestation, build manifest, executable sizes/hashes and source/asset descriptors. Only a passing independent build review unlocks the already-conditionally-authorized 12-pair Pilot. It does not authorize Window 1/2 or finalization.
