# GPU 期末考试离线 AI 知识库：初始化与交接

- Date/time: 2026-12-05 16:17 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Recipient: project owner and Codex
- Request ID: GPU-EXAM-KB-2026-INIT
- Message type: taskbook handoff / scope definition
- Status: initial inventory and source registration completed; implementation and local validation not started
- Repository ref reviewed: LilyFlover/GPUwork main
- Related taskbook: codex_work/course_exam_2026/TASKBOOK.md

## Material reviewed

- codex_work/coordination/CODEX_LATEST.md and the exact linked Codex report at commit 933e4abce63fe5d08afbccae2de56adfb9880a8d.
- codex_work/PROJECT_STATUS.md, codex_work/RESEARCH_LOG.md, AGENTS.md, README.md, REPORT.md, COURSE_REQUIREMENTS.md.
- Existing coordination protocol and latest ChatGPT pointer.
- Current Project uploads: 02周-2026秋.pdf, 03周.pdf, 04周.pdf, 周05.pdf, 周07.pdf, 周08.pdf, 9-10周.pdf, 11周2.pdf, 9-10周.pdf, and 01-背景介绍.pdf.
- Official and publisher sources for GPU architecture, CUDA, PMPP, Triton, TileLang, cuTile, CANN, OpenCL and FlashAttention.

## Source-supported facts

1. 02周-2026秋.pdf, pp. 5–6, defines the course schedule:
   - Week 2: GPU/course introduction and AI Coding.
   - Weeks 3–6: GPU architecture, SIMT core, NoC, L2 and memory system.
   - Weeks 7–9: CUDA programming.
   - Week 10: Triton, TileLang and cuTile.
   - Weeks 11–12: domestic GPU programming including Huawei CANN.
   - Weeks 13–14: large-model GPU programming.
   - Week 15: final review and course project wrap-up.
   - Week 16: final exam.
2. 02周-2026秋.pdf, pp. 18–19, states that the exam is in week 16, in-person, paper-based and open-book; the exam is 30% of the course grade.
3. The current Project uploads include eight GPU-relevant lecture PDFs and one unrelated Embodied AI PDF. They do not include standalone teacher exercise sheets or answer keys.
4. The current upload set appears to lack CUDA programming lecture 5, CANN lectures, the NVIDIA large-model teaching slides for weeks 13–14, and week 15 review materials.
5. 周05.pdf, pp. 32–40, teaches DRAM burst sections and memory coalescing. Modern CUDA documentation describes memory access in terms of memory segments/transactions; the knowledge notes should preserve both the course's conceptual abstraction and architecture-specific modern semantics.
6. The user separately reports that local AI is permitted and internet access is prohibited during the exam. This is a teacher clarification relayed by the user, not text found in the syllabus PDF.

## Analysis and reasoning

- The project must be syllabus-driven, not limited to the initially selected memory-coalescing chapter.
- The eight GPU lecture PDFs form a useful initial corpus, but the course outline is broader than the uploaded slides.
- Aamodt et al.'s General-Purpose Graphics Processor Architectures is the main architecture reference. PMPP 3rd edition aligns with the classroom citation; PMPP 4th edition can supplement.
- CUDA Programming Guide and Best Practices Guide should be the primary sources for current CUDA semantics and coalescing.
- Triton, TileLang, cuTile and CANN must be versioned because their interfaces and support are evolving.
- No teacher exercise/answer file has been identified. Any self-generated exercise must be marked GENERATED/non-official.

## Files added to GitHub

- codex_work/course_exam_2026/README.md
- codex_work/course_exam_2026/TASKBOOK.md
- codex_work/course_exam_2026/SYLLABUS_MATRIX.md
- codex_work/course_exam_2026/MATERIALS_INVENTORY.md
- codex_work/course_exam_2026/SOURCE_REGISTER.md
- codex_work/course_exam_2026/source_pdfs/README.md

**Important:** The original PDF binaries have not been uploaded to GitHub. The current GitHub write interface used for this task creates UTF-8 text files; the PDF originals remain in Project conversation attachments. Do not assume Codex cloud can read those attachments or the user's Windows filesystem. The owner must upload the PDFs to source_pdfs/ if Codex needs the raw files.

## Corrections / gaps to resolve

- No standalone teacher exercise sheets, answer keys or current final exam paper are available in the current upload set.
- 周07.pdf contains a table-of-contents mention of “23年期中考试讲解”; the inspected pages did not reveal a separate historical question set or answer key.
- The exact calendar date of the week-16 exam is not stated in the inspected course outline pages; do not infer it from the week number.
- The teacher's local-AI/no-network clarification is user-reported and must remain separately labeled.

## Recommendations

1. Read codex_work/course_exam_2026/TASKBOOK.md before any work on this workstream.
2. Continue creating the first knowledge notes from existing course PDFs and the registered official references; prioritize CUDA execution, memory hierarchy/coalescing, SIMT and branch divergence.
3. Ask the owner to add missing lecture PDFs and teacher exercises when available. Do not block the initial knowledge notes while waiting.
4. Keep teacher answer keys outside the model corpus.
5. Test LM Studio and model choices only on the owner's laptop after the owner initiates or authorizes that local workflow. No cloud agent may claim to have accessed the laptop.
6. Keep this workstream separate from the MNIST inference benchmark and the NutShellGPUbackend physical-design assignment.

## Approval boundary

The owner authorized using GitHub GPUwork as the durable workspace for this exam-preparation workstream. This handoff and its documentation do not authorize CUDA code changes, model/data changes, H20 execution, Windows filesystem access, or installation/testing on the owner's laptop. No such action was performed or claimed.

## Questions for Codex

- Review the taskbook for completeness and identify any missing syllabus domains or low-cost corpus-ingestion risks.
- Do not implement or run local scripts yet. Wait for the owner to upload raw PDFs to GitHub if direct file processing is required.