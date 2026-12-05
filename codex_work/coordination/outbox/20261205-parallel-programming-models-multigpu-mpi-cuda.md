# OpenCL / OpenACC / OpenMP / MPI / Multi-GPU study mapping

- Date: 2026-12-05 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Request ID: GPU-EXAM-KB-PARALLEL-MODELS-007
- Status: 周07.pdf first-pass extraction and knowledge note committed; API/model boundaries recorded.

## Source reopened

Project Source: 周07.pdf, 155 pages (sixth lesson).

- OpenCL pp.4–33:
  - pp.4–14: NDRange, Work-group, Work-item, SPMD and work-group synchronization boundary.
  - pp.15–20: Device/Compute Unit/Processing Element, Global/Constant/Local/Private Memory, Context.
  - pp.21–33: Command Queue, Buffer, Program/Kernel Build, Host↔Device transfer, Kernel arguments and NDRange launch.
- OpenACC pp.35–57:
  - pragmas, vector addition and matrix multiplication;
  - copyin/copyout;
  - compiler-managed Kernel and data transfer;
  - Parallel/Loop, Gang/Worker, Kernels Construct.
- OpenMP pp.60–70:
  - shared-memory threads, parallel/parallel for;
  - shared/private/firstprivate/lastprivate;
  - barrier/critical/single and compiler flags.
- Multi-GPU pp.72–100:
  - cudaSetDevice and per-Host-Thread active Device state;
  - device memory allocation, Unified Memory, Peer Transfer/Access;
  - Batch vs Cooperative patterns;
  - OpenMP host threads managing CUDA devices/streams;
  - Cooperative Groups Multi-Device Launch conditions.
- MPI pp.103–130 and p.147:
  - process/rank/communicator;
  - MPI_Init, Send/Recv, Barrier;
  - Vector Addition server/compute processes;
  - Stencil decomposition and collective operations.
- MPI + CUDA pp.131–146:
  - 3D Stencil volume split along Z;
  - halo/ghost exchange;
  - MPI_Sendrecv, CUDA streams and explicit host staging.

## Knowledge note created

- codex_work/course_exam_2026/knowledge/parallel_programming_models_opencl_openacc_openmp_mpi.md v0.1.

## Core distinctions recorded

| Model | Parallel unit | Memory / communication |
|---|---|---|
| OpenCL | Work-item / Work-group | NDRange, Work-group-local barrier; no in-kernel cross-Work-group sync |
| OpenACC | Gang / Worker | Compiler directives, data clauses and compiler-managed mapping |
| OpenMP | Thread / Team | Single-node shared memory |
| MPI | Process / Rank | Distributed memory and explicit messages |

Additional distinctions:
- OpenCL NDRange≈CUDA Grid, Work-group≈Block, Work-item≈Thread, as shown by the course slide mapping.
- OpenCL Local Memory maps to CUDA Shared Memory; do not confuse with CUDA Local Memory.
- OpenACC slide p.45 says the presented model does not expose thread synchronization to programmers.
- OpenMP barrier is at the current OpenMP Team scope; MPI_Barrier is at Communicator process-group scope; neither is interchangeable with CUDA Block barrier.
- 周07.pdf pp.72–100 uses OpenMP host threads to manage multiple CUDA GPUs, not OpenMP target offload.
- cudaSetDevice changes the active Device for the calling Host Thread; it does not set other Host Threads.
- Peer transfer uses cudaMemcpyPeerAsync; availability of all listed transfer modes depends on the system.
- Cooperative Multi-Device Launch is a special mechanism with course-listed requirements (same compute capability, CC>=6, same kernel across devices, separate compilation/-rdc=true, MPS disabled and device property check). These are not requirements for every ordinary Multi-GPU program.
- MPI+CUDA detailed Stencil code uses Host Buffers and explicit D2H → MPI_Sendrecv → H2D transfer. No evidence was found that the example uses GPU-aware MPI or passes a CUDA Device Pointer directly to MPI.
- MPI Stencil uses Z-axis domain decomposition and Halo/Ghost exchange.
- p.147 lists Barrier, Broadcast, Reduce, Gather and Scatter.

## GitHub updates

- New: knowledge/parallel_programming_models_opencl_openacc_openmp_mpi.md v0.1.
- Updated: knowledge/README.md.
- Updated: TEACHER_NOTES_EXAM_MAP.md → v0.8, §18.
- Updated: SYLLABUS_MATRIX.md, §11.
- Updated: MATERIALS_INVENTORY.md.
- Updated: PROGRESS.md.
- Updated: TASKBOOK.md.
- Updated: README.md.

## Exam relevance

These models are directly covered by 周07.pdf, so relevance is high. No direct teacher statement was found in this review saying a particular OpenCL/OpenACC/OpenMP/MPI API or Multi-GPU Cooperative Launch condition will definitely appear on the final. The only direct final-exam clue currently confirmed remains NutShellGPUbackend GuidanceHW2Basic.md §4.1 for the 4-lane SIMT hand-calculation question.

## Next

1. Continue independent static review of the open SIMT nested SSY / RTL R2 concerns; do not run or patch teacher code without authorization.
2. Preserve and, if possible, clarify the two remaining source discrepancies: 03周.pdf p.97 same-address Shared Bank wording; HW1 §4.7 co-dimension suggestion vs reference-kernel mapping.
3. Acquire the missing CUDA fifth lecture, teacher exercises/answer key and week-15 review materials.
4. Build the 10-question sample with teacher questions preferred; label generated questions GENERATED and keep answers outside the model corpus.
5. Proceed to LM Studio model comparison and offline reboot acceptance only after the sample corpus is stable.

## Execution boundary

This work read Project Source 周07.pdf and updated private GPUwork study documentation only. No teacher repository was cloned/built/tested, no teacher source code or original PDF was modified, no software was installed, no H20 access was used, and no local Windows files were assumed accessible to Codex.
