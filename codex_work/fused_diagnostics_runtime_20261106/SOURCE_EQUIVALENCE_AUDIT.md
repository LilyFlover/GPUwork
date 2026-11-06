# Fused Diagnostic Runtime — static source-equivalence audit

Date: 2026-11-06 UTC. Status: **source review only; no syntax/build/runtime/numerical/performance claim**.
Branch: `codex/fused-diagnostic-runtime-20261106`.
Exact base: `94a604bd387207f9659aa915770a234b0def6510`.
Controlling design: `0b042d12af74dad338d1a577e0d46908f0db4c1a` DESIGN_V2_1; handoff `9de9efbd6dea73a8d9f1891f4500f3223aa0ac8a`; assignment `4f0cd951a8e8782556ad29790c61843a1d6b6a1e`.

## Verified byte evidence

Read Git blobs at the exact base with `git show`, compare bytes to current root and new frozen files, hash with hashlib.sha256. This is file inspection, not execution of diagnostic code.

| Source | bytes | SHA256 |
|---|---:|---|
| main.cu | 20546 | d548c7123c34a129ba35f2fc8c64c35dcbf9a315296f5c4f9a6700f9f6d2a540 |
| optimized_infer.cuh | 6161 | fd6b30479b610cba204c4636802956f5658f9f2861d9f4df5a8df9f2be41c103 |
| inference_config.h | 169 | 158e95c22a9867ac26faf5c296da8852310007debd7c0d968b0b69be4ba340ff |
| CMakeLists.txt | 906 | fb804471c032064155362e5f3661c492111bbf53f19b47a6d09d11d1490362d0 |

All four comparisons were byte-equal. Frozen files were chmod 0444 at creation. Git cannot preserve read-only permissions across checkout; SHA gates, documented immutability and review enforce future integrity, not a filesystem security guarantee. Frozen CMake is evidence and never invoked. `SOURCE_HASHES.json` inventories every new runtime source/document/template/test file with actual byte length and SHA256; it excludes itself and contains no build/device/run values.

The five copied host launch statements were compared as stripped text against original lines 101,102,122,123,125 in optimized_infer.cuh: identical, including LAUNCH checks. No kernel body is copied/edited: original kernel definitions are included directly from frozen sources.

Literal schedule bytes were hashed without importing/executing protocol.py: pilot 12 / window1 101 / window2 101 pairs, all three SHA256 match the immutable v2.1 appendix. This checks static schedule content; it is not a driver test.

## Operation mapping to frozen base

Line references below refer to immutable root files at base, also byte-identical frozen snapshots.

| Original location | Diagnostic location / behavior |
|---|---|
| main.cu:22,24–42 | frozen includes/defaults/error checks/Device implementation used unchanged; no root include |
| main.cu:255–267 | read_model unchanged: model header/count/checksum/finite validation |
| main.cu:294–297 | check_platform unchanged; actual device identity separately queried later |
| main.cu:377–382 | run(): same read_binary/check_images, InferenceNet, weights put, pinned allocations, copy and one InferenceStream |
| optimized_infer.cuh:95–98 | same exact device buffers, sizes and allocation order, including currently unused buffers |
| main.cu:383–389 | fixed N/batch specializes original warmup loop to its one 512-image iteration; calls original net.forward(512,"fused",stream), same H2D/no D2H/final sync |
| main.cu:390–391 | TotalEvents created after warmup sync, original cudaEventCreate then begin record |
| main.cu:392–397 | 20 measured batches, last272; same H2D byte count/offset, same net tensors and D2H offset |
| optimized_infer.cuh:101 | K1 fused_conv_pool<1,28,8,1,true>, grid(8,b),128 threads, raw/w/w+200/p1 |
| optimized_infer.cuh:102 | K2 fused_conv_pool<8,12,16,4,false>, grid(4,b),64 threads,p1/w+208/w+3408/p2 |
| optimized_infer.cuh:122 | K3 tiled_dense<256,64,true>,grid(4,ceil(b/16)),block(16,16),p2/w+3424/w+19808/f1 |
| optimized_infer.cuh:123 | K4 tiled_dense<64,10,false>,grid(1,ceil(b/16)),block(16,16),f1/w+19872/w+20512/z |
| optimized_infer.cuh:125 | K5 inference_argmax,ceil(b/256),256 threads,z/pred; original strict-greater tie behavior |
| main.cu:398–399 | same end record, one final end synchronize, total elapsed only afterward |
| main.cu:400–404 | stdout remains ordered newline integer labels; stderr replaced with expanded structured record |
| optimized_infer.cuh:128–139 | Pinned/InferenceStream allocation/destruction definitions untouched |

For every measured batch: H2D + exactly five kernels + D2H, one stream FIFO. No independent normalize/ReLU/pool launch is invented. Full path transfers 31,360,000 input bytes and 40,000 output bytes. Static counts, not measured traffic.

## Intended host-only differences and justification

1. New entry includes frozen main with a renamed unused main function. Original source is not edited. Fixed official shape/fused/batch512 validation rejects other settings; this is diagnostic specialization, not a new course infer default.
2. Same five launches live in diagnostic_forward.cuh to place B marks immediately after each original LAUNCH. Local references alias the same InferenceNet members. No arithmetic, weight index, launch argument or kernel body change.
3. A/B share four steady_clock calls. Both use same common source; stage macro controls only instrumentation/related fields. These clocks themselves can perturb enqueue vs historical builds. No claim of historical binary equivalence.
4. B creates 160 default timing events before inner warmup and records 8/batch during measured path. A compiles out stage event storage/create/record/elapsed/destroy. B reads 140 intervals only after original final synchronization, no per-stage sync/query/polling. Default event flags, no schedule flags or correction.
5. TotalEvents retains original create API and placement but adds partial-construction cleanup, checked destruction and RAII fallback; this intentional host error-handling difference is outside the GPU measured path. Frozen allocators/stream destructor remain unchanged, including their original unchecked cleanup APIs. No allocation is added inside the full path.
6. Actual-device queries, elapsed formatting and JSON construction are after timing/sync. UUID uses the already queried current properties; no unsupported runtime UUID API or Driver API linkage. PCI optional query records real code. Extra metadata/cleanup/JSON cost remains inside Process Time. Event objects are explicitly destroyed before stdout serialization instead of original scope exit; only post-timing cleanup ordering differs.
7. Environment/config validation moves before initialization and rejects unapproved values; error messages redact arbitrary exception content. Normal successful inference is unchanged. Successful stdout uses the same ostringstream decimal newline formatting; stderr is a different documented diagnostic schema.
8. Fixed one-iteration inner warmup removes general N/batch loop bookkeeping; no extra GPU operation. The measured host forward removes dynamic backend branches by explicitly selecting fused launches. This is the minimum shared launch path needed for stage boundaries, not a performance optimization; comparison is **new A vs new B**, not new A vs historical binary cost.
9. New independent CMake selects a new explicit profile. Root CMake did not prove historical Release; this profile is not a historical reconstruction. Toolchain paths/versions remain unresolved until separately approved preflight. No root cache or add_compile_options used.
10. Parent driver/capture/schema/tests/templates are offline orchestration. They never provide predictions to infer, change model or train. Labels are parent-only; accuracy/prediction checks run after actual child output.

## Protected-file audit and scope limits

Git diff against base for root main.cu, optimized_infer.cuh, inference_config.h, CMakeLists.txt, scripts/, v0/, model/, data/, result.png, result_final.png, runs/, baselines/, snapshots/ is empty. Final full branch diff must contain additions under diagnostics/ and runtime docs/new inbox plus branch CODEX_LATEST only. No historical assets copied, generated or edited. Nothing was read on Windows or H20. Historical Cohort B binary has not been acquired or verified; no SHA is invented or borrowed from Cohort A.

## Unverified / review gates

Source text matching is not compilation or numerical equivalence. Compiler support, generated macro/flag/link profile, CUDA API availability, event lifetime under failure, strict child-output validation, stdout identity, actual runtime properties and driver process cleanup all require future approved verification. CPU mock tests are only delivered as source and do not cover the full end-to-end fault matrix. SIGKILL/power/storage failure may prevent buffered logs being persisted; no false completion/resume is allowed. No GPU/host time or accuracy has been newly measured.

No intentional v2.1 algorithm/protocol change is proposed. Implementation clarifications: UUID is queried through cudaDeviceProp.uuid; optional missing identity requires pre-approved policy; descriptive Pilot paired-difference threshold must be predeclared and never authorizes continuation. Review these choices before any execution.
