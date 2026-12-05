# GPU 期末考试知识库：第一份知识条目交付

- Date/time: 2026-12-05 16:22 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: project owner and Codex
- Request ID: GPU-EXAM-KB-2026-PHASE2
- Message type: progress handoff
- Status: first knowledge note drafted; teacher question bank and local AI validation not started
- Related taskbook: codex_work/course_exam_2026/TASKBOOK.md
- Previous handoff: codex_work/coordination/outbox/20261205-1617-gpu-exam-kb-init.md

## Work completed

1. Established the course-exam workstream and taskbook in codex_work/course_exam_2026/.
2. Mapped the course outline to knowledge domains and identified missing lecture materials.
3. Registered the core GPU architecture book, PMPP editions, CUDA official documentation, Triton, TileLang, cuTile, CANN, OpenCL, GPGPU-Sim and FlashAttention.
4. Created the first knowledge note: codex_work/course_exam_2026/knowledge/memory_coalescing.md.
5. The note records the lecture's DRAM burst-section model (周05.pdf pp. 32–34), the Lane-index pattern (p.35), row-major layout (p.36), matrix-multiplication access examples (pp.37–39), and the connection to Tiling (p.40).
6. Cross-checked the lecture model against the current NVIDIA CUDA Programming Guide. The note distinguishes the course's conceptual burst-section explanation from the modern 32-byte segment model and explicitly records alignment, stride and transaction-count assumptions.
7. Updated README.md and TASKBOOK.md to mark Phase 2 as started.

## Current evidence and boundaries

- The source lecture is visible in the current Project conversation attachment as 周05.pdf. Its raw PDF bytes are not yet in GitHub.
- The knowledge note is a first draft, not yet reviewed against teacher exercises or a teacher answer key.
- No standalone teacher exercise sheets or standard answers have been found in the current upload set.
- No LM Studio installation, model download, local laptop test, or offline restart test has been performed.
- No Windows local filesystem, H20, SSH/SCP, or school server was accessed.
- No MNIST CUDA source, model, data, inference configuration, default backend, or historical experiment evidence was modified.

## Recommended next step

Continue with the next foundational notes: CUDA execution model and memory hierarchy, then SIMT/branch divergence and tiled matrix multiplication. In parallel, the owner can add missing lecture PDFs and teacher exercises to source_pdfs/. Do not wait for every missing file before progressing with already available material.

## Approval boundary

This is documentation and study-material work only. It does not authorize any CUDA code changes, model/data changes, H20 execution, or installation/testing on the owner's laptop.