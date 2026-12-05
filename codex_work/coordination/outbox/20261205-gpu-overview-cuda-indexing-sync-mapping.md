# GPU Overview / NoC / L2 / DRAM and CUDA Indexing / Sync Mapping

- Date: 2026-12-05 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Request ID: GPU-EXAM-KB-ARCH-CUDA-006
- Status: first-pass classroom page mapping and teacher-spec study notes committed; source boundaries and one slide-extraction ambiguity recorded.

## Sources reopened

### Course PDFs

- 02周-2026秋.pdf pp.5–6: course outline lists GPU architecture overview, SIMT core, NoC, L2 and memory system in weeks 3–6.
- 03周.pdf pp.8–9: GPU overview and GPGPU-Sim system structure; pp.34–37: SIMT Core, cache subsystem and NoC; pp.94–100: storage types; pp.102–103: CTA scheduling.
- 周05.pdf pp.24–30: DRAM Core Array, burst, banking and off-chip memory subsystem.
- 04周.pdf pp.24–28, 48–52, 82–86, 107, 114–116, 120–133: Host/Device, Grid/Block/Thread, index formulas, row-major, CUDA memory spaces, block barrier, tiled matrix multiply and arbitrary-size boundary handling.
- 周05.pdf pp.4–14, 44–64, 68–73, 79–88: multidimensional thread linearization, warp grouping, control divergence, 1D/2D convolution, ghost elements, tiled convolution, pitch, constant mask and data reuse.

### Teacher Gitee specifications

- NutShellGPU 00 册 §§2–4.4: system topology, GPC/NSM, NoC and Memory Partition.
- NutShellGPU 01 册 §§1–3, 7: execution hierarchy, 3D thread/CTA linearization, CTA barrier, memory fence and atomic semantics.
- NutShellGPU 04 册 §§7–9, 11–13: address mapping, NoC, L2 slices, FR-FCFS, GDDR5 bank/row timing and memory ordering.

## New knowledge notes

1. codex_work/course_exam_2026/knowledge/gpu_overview_noc_l2_dram.md v0.1
2. codex_work/course_exam_2026/knowledge/cuda_indexing_sync_tiled_patterns.md v0.1

Knowledge index updated: knowledge/README.md.

## Key findings and boundaries

### GPU architecture / NoC / L2 / DRAM

- The course outline explicitly includes NoC/L2/memory system.
- The currently available lecture PDFs give high-level NoC/L2 architecture diagrams and more direct DRAM burst/banking coverage. They do not fully spell out NoC flit/virtual channel/arbitration, L2 slice associativity/MSHR, MP hashing or FR-FCFS internals.
- These internals are taken from NutShellGPU Gitee specs, not attributed to lecture slides.
- NutShellGPU 00 册 explicitly positions the model as a textbook baseline broadly aligned with public Fermi/Kepler-era architecture, without graphics pipeline. Its 4 GPC/16 NSM, crossbar, 6 MP, 1.5 MiB L2, 6×32-bit GDDR5 and 120 GB/s parameters must not be generalized to modern GPUs.
- The note distinguishes PCIe (Host↔GPU) from NoC (NSM↔MP), MP from L2 slice/channel, and row hit from row miss.
- NutShellGPU nominal latencies are model configuration values, not real GPU measurements: L1D hit 30 cycles; L2 hit incl. NoC round trip 180; DRAM row hit 400; row miss 400+tRP+tRCD≈424 at 1 GHz, excluding queueing.

### CUDA indexing / synchronization / parallel patterns

- 1D index: blockIdx.x*blockDim.x+threadIdx.x.
- 2D index: Row=blockIdx.y*blockDim.y+threadIdx.y; Col=blockIdx.x*blockDim.x+threadIdx.x; row-major address Row*width+Col.
- Pitch may differ from width; address should use Row*Pitch+Col when row padding exists.
- 周05.pdf pp.5–6 says multidimensional Block threads are row-major linearized before Warp partitioning; it also warns not to rely on Warp execution order. NutShellGPU 01 册 supplies a model-specific x-fastest 3D linearization formula and fixed 32-lane Warp.
- 04周.pdf p.107 says all threads in a Block must reach __syncthreads(). NutShellGPU 01 册 §7.1 says CTA barrier must be unconditionally reached by all CTA threads; conditional partial arrival is undefined in that model.
- NutShellGPU 01 册 §7 distinguishes BAR.SYNC (rendezvous), MEMBAR (memory ordering only; does not wait for other threads) and ATOM (indivisible operation).
- Tiled MatMul uses two barriers per tile iteration: after cooperative load and after consumption before overwriting shared tile.
- For arbitrary sizes, M-tile load, N-tile load and output-valid predicates are separate. Invalid input tile elements are zero-filled in the course example; threads with invalid outputs may still need to load shared data.
- 04周.pdf p.131 text extraction shows the closing brace of the output-valid if before __syncthreads(); the barrier therefore appears outside that guard and inside the tile loop, consistent with p.107's unconditional Block-barrier rule. No conditional-barrier issue is evidenced by the extracted order.
- 周05.pdf p.48 lists ghost-element policies such as zero or boundary replication; p.49–50 uses zero for 1D convolution.
- Tiled 1D convolution input tile width is O_TILE_WIDTH+MASK_WIDTH-1; the note records the course data-reuse estimate and its caveat that edge ghost elements are ignored.

## GitHub updates

- New: knowledge/gpu_overview_noc_l2_dram.md
- New: knowledge/cuda_indexing_sync_tiled_patterns.md
- Updated: knowledge/README.md
- Updated: TEACHER_NOTES_EXAM_MAP.md → v0.7, §§16–17.
- Updated: SYLLABUS_MATRIX.md, sections 9–10.
- Updated: MATERIALS_INVENTORY.md.
- Updated: PROGRESS.md.
- Updated: TASKBOOK.md.
- Updated: README.md.

## Exam relevance

- GPU overview/NoC/L2/DRAM and CUDA indexing/synchronization/tiled patterns are high relevance because they are explicitly in the syllabus and covered by the available lecture PDFs.
- No direct teacher statement was found in this review saying these detailed NoC/L2/FR-FCFS or particular CUDA kernel snippets will definitely appear on the final.
- The only direct final-exam clue currently confirmed remains NutShellGPUbackend GuidanceHW2Basic.md §4.1 for a 4-lane SIMT hand-calculation question.

## Next

1. Continue the open SIMT nested SSY / RTL R2 independent static review; do not run or patch teacher code without user authorization.
2. Map OpenCL, OpenACC, OpenMP and MPI from currently available course materials; do not invent the missing CUDA fifth lecture.
3. Preserve and, if possible, clarify the existing source discrepancies: 03周.pdf p.97 same-address Shared Bank wording; HW1 §4.7 co-dimension suggestion vs reference kernel mapping; 04周.pdf p.131 barrier text extraction.
4. Only after source mapping is stable, prepare the 10-question sample and independent answer key.
5. Then proceed to LM Studio model comparison and offline reboot acceptance.

## Execution boundary

This work reopened Project PDFs and public Gitee architecture specifications and updated only study notes/private GPUwork documentation. No teacher repository was cloned/built/tested, no source code or original course PDF was modified, no software was installed, no H20 access was used, and no local Windows files were assumed accessible to Codex.


## Addendum — p.131 barrier source recheck

A follow-up read of the exact extracted page text confirms the closing brace for the output-valid if appears before __syncthreads(). The barrier is therefore outside the output-valid conditional in the extracted code order. The earlier concern was overcautious and has been removed from the knowledge note, teacher map, syllabus map, materials inventory, progress and taskbook. No p.131 barrier discrepancy is currently recorded.
