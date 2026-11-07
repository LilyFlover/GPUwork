# ChatGPT Independent H20 Build Evidence Review

- Date: 2026-11-07 (Asia/Shanghai)
- Reviewer: ChatGPT / Huazai
- Request: `fused-slow-state-diagnostic/validation-build-h20-pilot`
- Source implementation commit: `657ddbceb54780c87ac49da7dedf53e5045807fc`
- Build ID: `h20diag-20261107-01`
- Windows Pull operation reviewed: `op-20261107t120608z-d4617b24cc85482887f3d5017d002b87`
- Uploaded archive SHA256: `9219da855d82156ea0ac17d42db7bd4eddf76aecd6370d202e823e4865e63ef2`
- Build manifest SHA256: `e5f19be954a8b6bf055cf37bf037b86fb12a26daeb39c4f04a76757010c0b05f`

## Decision

**BUILD EVIDENCE: PASS WITH QUALIFICATIONS. Release the already owner-authorized 12-pair / 48-process feasibility Pilot, with the strict runtime device-identity gate retained.**

This is not a claim that the Pilot has run. Neither executable has been launched; the build manifest correctly records `device=null` and `device_status=unqueried_until_actual_infer`. No formal 101-pair window, causal attribution, final acceptance, default promotion, or finalization is authorized by this review.

## 1. Independent archive verification

The uploaded `result.zip` was opened and checked locally:

- ZIP CRC/integrity test: pass.
- 103 entries, 3,333,713 uncompressed bytes.
- No duplicate names, absolute paths, parent traversal, symlinks, or encrypted entries.
- `SHA256SUMS`: all 102 listed payload entries independently recomputed and matched.
- The nested source ZIP SHA256 matches `source-bundle-manifest.json` and `source-bundle-COMPLETE.json`.
- Nested source package: 53/53 files match their manifest sizes and SHA256 values.
- `reviewed_source.sha256`: 25/25 reviewed diagnostic files match.
- Build manifest diagnostic source descriptors: 19/19 match the nested source package.
- Build manifest JSON Schema validation: 0 errors, using the bundled Draft 2020-12 schemas and local references.
- Toolchain attestation SHA256 matches the build manifest descriptor.

The Windows Pull result and the uploaded bytes agree on the ZIP SHA256. The second Pull created another archive operation for the same bytes; both archives should be retained.

## 2. Source and build identity

- Source package commit: `657ddbceb54780c87ac49da7dedf53e5045807fc`.
- Frozen source base: `94a604bd387207f9659aa915770a234b0def6510`.
- Build manifest status: `captured_awaiting_independent_review`, as expected.
- Configure, build, and build-manifest capture exit codes: all 0.
- All 21 captured preflight/configure/build/capture exit-code files contain 0.
- Build log links both `infer_host_timed` and `infer_stage_timed`; both targets report 100% built.
- Both binaries are ELF64 x86-64 executables. Their embedded CUDA fatbin strings include `.target sm_90`.
- A executable: 1,542,912 bytes; SHA256 `8902854fcd81c61c1ff61888392a77902953a38ed2e67087ca070a701b1ff2b9`.
- B executable: 1,547,664 bytes; SHA256 `1cc42ccbd4105b85002a5991a7bb4e40815accc211626eaeab e6ca2068f64b01`.

The two compile commands use the same translation unit and are identical except for `GPU_STAGE_EVENTS=0` versus `GPU_STAGE_EVENTS=1` and the corresponding target object path. Both use `APP_INFER=1`, CUDA 12.6.85 NVCC, GCC 11.4.0, C++17, `-O3 --expt-relaxed-constexpr -lineinfo -DNDEBUG`, and explicit `compute_90,sm_90`. The CMake cache records Release, architecture 90, static CUDA runtime, no IPO, and no separable compilation. Link commands use `cudadevrt` and `cudart_static`; no cuDNN/cuBLAS/third-party deep-learning library appears.

One non-fatal NVCC warning remains: `stage_sum` is unused in the A build where stage events are compiled out. It does not prevent either target from linking and does not alter the intended A/B macro distinction.

## 3. Asset identity

Build manifest descriptors record:

- Images: `bc9f8f501f39b3ca61f899a2f402edf2024bde012b73223431b6bd735e47a165`.
- Labels: `52aa149c856ca033d02e1d2e5cc61033b4c56ed4a56f0edc328206a178c42126`.
- Model: `91d6e6b88f1c7140bcfe97ca86316d9b4920e73361b82d6712227b6ce7d22fd9`.
- Official data manifest: `ff4b4554faf294ec2a0caf25d882c693c4ef1580ae0a81576e397aa83f583214`.

The image, label, and model hashes exactly match the previously audited Phase A handoff/audit values. The H20 capture script also checks the official manifest's four raw MNIST MD5 values, test shape, and image/label hashes and reported `ASSET_IDENTITY=PASS`. The raw model/data/official-manifest files are intentionally not included in this evidence ZIP, so their bytes cannot be re-hashed from this upload; the recorded descriptors and prior audit are the available evidence. The published Cohort B handoff does not expose its literal asset hashes, so this review does not claim a byte-for-byte comparison to Cohort B.

## 4. Toolchain and device qualifications

- Observed host: Ubuntu 22.04.5 LTS, kernel 5.15.0-164-generic, x86_64.
- CMake 3.22.1; NVCC 12.6.85; GCC 11.4.0; `compute_90` and `sm_90` available.
- GCC 11.4.0 is within NVIDIA CUDA 12.6's stated x86_64 GCC range. The exact Ubuntu 22.04.5 / kernel 5.15.0-164 tuple is not an exact Table 1 row in the cited CUDA 12.6.2 guide; Section 1.2 separately lists Ubuntu 22.04.x support through standard EOSS. Retain this qualification; it is not evidence of incompatibility.
- `nvidia-smi` reports one NVIDIA H20 and UUID `GPU-56457adf-753e-a4f6-1a65-163f76a3611c`, but reports PCI bus ID as `[N/A]`. The captured host-level `/proc/driver/nvidia/gpus` output lists multiple H20 devices with different UUIDs; those host entries must not be substituted for the actual process-visible CUDA device.
- The Pilot must retain `optional_identity_policy=require_available`: actual infer-process CUDA UUID and PCI bus ID must both be available. The executable also must report name `NVIDIA H20`, compute capability 9.0. If either UUID or PCI identity is unavailable, stop the phase and preserve the incomplete evidence; do not relax policy or substitute host-level metadata without a separate owner decision.

The toolchain attestation's status string `approved_for_future_build` is semantically stale after the build; the actual configure/build evidence is separately captured and passed. Do not interpret that string as phase-execution approval.

## 5. Pilot boundary

The existing owner authorization covers only the pre-registered 12-pair feasibility Pilot:

- 12 pairs, 6 AB / 6 BA.
- 24 external warmup processes + 24 measured processes = 48 processes.
- Each process uses the full official N=10,000 dataset and its fixed internal 512-sample warmup.
- A is `GPU_STAGE_EVENTS=0`; B is `GPU_STAGE_EVENTS=1`.
- The pre-registered schedule SHA256 is `83870828e02291378bae1d5f204347cc21c9d741070ab8e0ff8de905b5608316`.
- A 10% paired full-path relative-difference flag is predeclared for descriptive annotation only; it is not an acceptance, unbiasedness, or instrumentation-overhead threshold.
- Stop on any mandatory validation/CUDA/output/identity/persistence failure. No retry, replacement sample, automatic resume, Window 1/2, `finalize.py`, `pack.py`, merge, or default change.

The new Pilot can characterize only this frozen diagnostic build. The historical Cohort B executable has not been recovered, so the Pilot cannot by itself prove the cause of the historical slow state.

## 6. Actions not performed

No diagnostic executable was run, no infer process or CUDA kernel was launched, no Pilot was started, no profiler was used, and no root inference/config/default/model/data/history/archive was modified.

**Disposition: build evidence accepted with the qualifications above; issue the phase-specific approval bound to this build-manifest SHA and the frozen Pilot schedule.**
