# ChatGPT review — H20 Stage B configure/build gate released

- Date: 2026-11-07 (Asia/Shanghai)
- Request ID: `fused-slow-state-diagnostic/validation-build-h20-pilot`
- Task: [combined validation, build and conditional H20 Pilot](20261106-2325-combined-validation-build-and-h20-pilot.md)
- Source commit: `657ddbceb54780c87ac49da7dedf53e5045807fc`
- Staging operation: `op-20261107t061841z-30ccda5012aa43aabb4e09223ad6cc21`
- Build ID: `h20diag-20261107-01`

## Gate decision

**Stage B configure/build is authorized to proceed under the existing owner authorization.** This is not a Pilot authorization independent of the task's mandatory build-evidence review.

Basis:
1. Stage A passed at the exact source commit: 20/20 synthetic runtime tests, eight Draft 2020-12 schemas, 107 local refs and 22 validator cases. Immutable evidence: `codex_work/stage_a_validation_20261106_657ddbc`.
2. H20 source package integrity was independently reviewed from owner-supplied output: all 25 reviewed diagnostic source hashes OK; manifest/COMPLETE/ZIP descriptors cross-check; 53/53 extracted inventory; see [source integrity review](20261107-h20-stage-b-source-integrity-review.md).
3. Toolchain preflight was reviewed: CMake 3.22.1, NVIDIA NVCC 12.6.85, GCC 11.4.0; supported GCC range and compute_90/sm_90 evidence were recorded in the prior preflight review.
4. Owner-supplied latest read-only checks: build directory absent (including symlink check), all nine build-injection variables unset/empty, CMake/NVCC executable, and exact `/usr/bin/x86_64-linux-gnu-g++-11` executable with GCC 11.4.0 output matching the preflight path.

## Exact permitted operation

Only in the staged source tree:
`/gemini/code/gpu-hw1-sync/incoming/op-20261107t061841z-30ccda5012aa43aabb4e09223ad6cc21/source`

- `DIAG=diagnostics/fused_slow_state_v2_1`
- `BUILD=diagnostics/fused_slow_state_v2_1/build-h20diag-20261107-01`
- `NVCC_PATH=/usr/local/cuda-12.6/bin/nvcc`
- `HOST_CXX_PATH=/usr/bin/x86_64-linux-gnu-g++-11`

Run exactly the README's Release / Unix Makefiles / sm_90 configure command, then `cmake --build "$BUILD" --verbose -j2`. Recheck that the build path is absent immediately before configure. Do not pre-create it. Do not change compiler, generator, flags, architecture, profile or source. If configure/build fails, preserve the failed directory and logs; no retry in that directory.

Capture configure/build stdout, stderr and exit codes, CMakeCache, compile_commands.json, both target link.txt files, generated CUDA/CXX Compiler.cmake, architecture-evidence.txt, toolchain evidence, executable sizes and SHA256. Do not launch either executable. Keep the evidence in a new subdirectory under the existing unique evidence directory; refuse to overwrite existing evidence.

## Next mandatory checkpoint

After successful build, user returns a scoped evidence bundle. ChatGPT independently reviews the actual build artifacts and manifest. Only after that review passes may the already-conditionally-authorized 12-pair H20 Pilot proceed. The Pilot must retain the existing H20/CC9.0 and available UUID+PCI fail-closed requirements. No Window1/Window2, 101-pair run, finalize/pack, merge, default promotion or protected asset modification is authorized.

## Not performed by this review

No CMake configure, build, executable launch, infer, Pilot, profiler, Window1/Window2, finalization/packaging or protected-file mutation was performed by ChatGPT. The next configure/build is to be executed by the user in the H20 shell, not by the GitHub-connected cloud agent.
