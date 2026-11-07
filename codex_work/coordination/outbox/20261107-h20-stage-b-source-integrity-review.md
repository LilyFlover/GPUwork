# ChatGPT 补充审查：H20 Stage B 源码包完整性证据

- Date: 2026-11-07 (Asia/Shanghai)
- Request ID: `fused-slow-state-diagnostic/validation-build-h20-pilot`
- Source commit: `657ddbceb54780c87ac49da7dedf53e5045807fc`
- Staging operation: `op-20261107t061841z-30ccda5012aa43aabb4e09223ad6cc21`
- Build ID/path reserved: `h20diag-20261107-01` / `diagnostics/fused_slow_state_v2_1/build-h20diag-20261107-01`
- Evidence basis: owner-pasted H20 terminal output. ChatGPT did not access H20 or the Windows machine directly.

## Verdict

**Pinned source package integrity: PASS on the supplied read-only output. Configure/build: not yet released by this supplement, pending an explicit fresh-build-directory and build-environment check.**

## Evidence observed

- Resolved toolchain paths printed:
  - CMake: `/usr/bin/cmake`
  - NVCC: `/usr/local/cuda-12.6/bin/nvcc`
  - Host C++: `/usr/bin/x86_64-linux-gnu-g++-11`
- The 25 exact diagnostic files in `FDR04_TAIL_GUARD_SHA256SUMS` all report `OK`.
- Bundle manifest SHA256: `600608f4b4478a068bd551299a88834e375cdf8887a3790b9c1ca90e97ee64d4`.
- COMPLETE SHA256 from `bundle_hashes.txt`: `c4e23f88b0753a011c01cae76f29720cd854260258f403f40de7bc1a1ee43c46`.
- COMPLETE declares schema 2, state complete, source commit `657ddb...`, profile `fused-diagnostic-v2.1`, file_count 53, manifest size 9838 and the matching manifest SHA above.
- COMPLETE ZIP descriptor: 148450 bytes, SHA256 `746d2cbb1d3d8fe735ee0f4174e60499278f810f24b1b48a90c8737c5a25bc0f`.
- The supplied read-only verifier reports `MANIFEST_SHA256=PASS`, `ZIP_SHA256=PASS`, `COMPLETE_CROSSCHECK=PASS`, `EXTRACTED_FILES=53/53`, `SOURCE_INVENTORY=PASS`.

The source package and extracted source inventory are therefore sufficiently reconciled for this handoff gate, based on the terminal output provided. This does not mean ChatGPT independently recomputed those remote hashes; the evidence is user-supplied.

## Remaining pre-configure gate

The supplied output does not show whether the reserved build path already exists or is a dangling symlink. It also does not show whether build-injection environment variables are nonempty. Before configure, run a read-only check for:
1. `BUILD=/gemini/code/gpu-hw1-sync/incoming/op-20261107t061841z-30ccda5012aa43aabb4e09223ad6cc21/source/diagnostics/fused_slow_state_v2_1/build-h20diag-20261107-01` being absent under both `test -e` and `test -L`.
2. The following variables being unset or empty: `CXXFLAGS CUDAFLAGS CPPFLAGS LDFLAGS NVCC_PREPEND_FLAGS NVCC_APPEND_FLAGS CUDACXX CUDAHOSTCXX CMAKE_TOOLCHAIN_FILE`. Report only SET vs UNSET_OR_EMPTY, never their values. If any is SET, stop; do not silently unset or alter it.
3. The three resolved compiler paths being executable.

No configure/build command has been run or authorized by this review supplement yet. If all three checks pass, the existing owner authorization and prior Stage A pass allow the exact isolated Release configure/build in the project task, using only the reserved fresh build ID and the documented command. Do not mkdir the build path first. Configure itself creates it. If the path exists, stop and preserve it; do not delete/reuse it or silently select another ID.

## Device identity caveat

The previously reviewed nvidia-smi vs `/proc/driver/nvidia/gpus` UUID/BDF mismatch remains unresolved. It is not a blocker to compiling an explicit sm_90 binary, but the actual infer process must later report a reconciled CUDA device identity. The existing Pilot `require_available` UUID and PCI policy remains fail-closed; do not relax it.

## Not performed

No configure/generate, compilation/link, executable launch, infer, Pilot, Window 1/2, profiler, finalization/packaging, default/config/model/data change, or historical-asset mutation is evidenced by this supplement.
