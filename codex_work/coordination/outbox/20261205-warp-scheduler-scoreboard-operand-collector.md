# Warp Scheduler, Scoreboard, Operand Collector and Replay mapping

- Date: 2026-12-05 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Request ID: GPU-EXAM-KB-MICROARCH-005
- Status: classroom page mapping and teacher Gitee model mapping completed for first pass; model-specific differences recorded.

## Course PDFs reopened

### 03周.pdf

- pp.39–44: SIMT core fetch/decode/I-Buffer/issue; p.43 explicitly lists Round-Robin Priority; p.44 lists post-issue actions.
- pp.49–50: Scoreboard, data readiness, RAW/WAR/WAW, issue-stage role.
- pp.53–55: Operand Collector, Register File Bank, bank arbitration and timing.

### 9-10周.pdf

- pp.4–6: One-Loop Approximation introduction and basic SIMT execution pipeline.
- pp.66–75: Warp Scheduling under ideal memory, fine-grained multithreading, Round-Robin and latency hiding.
- pp.91–104: Two-Loop Approximation and Scoreboard, including Coon-style short dependency vectors.
- pp.106–117: Three-Loop Approximation, banked register file and the role of Operand Collector.
- pp.141–145 and p.163: Operand Collector microarchitecture and timing.
- pp.182–190: Instruction Replay and structural hazards.
- pp.56–60: convergence-barrier/spin-lock scheduling example (extension/research context, not the basic RR scheduler).

## Teacher Gitee sources

- NutShellGPU 03册 §§5–8: Warp eligibility/RR scan, Coon-style 4-entry per-Warp Scoreboard, 4 single-port RF banks, 8 Collector Units, writeback priority and RF conflict handling.
- scoreboard.sv: 4 outstanding destination-register entries per Warp; depvec==0 required to issue; W-stage writeback releases.
- operand_collector.sv: 4 RF banks and 8 Collector Units; writeback occupies one bank first, up to 3 other banks can read; RF bank conflict delays collection but does not trigger LSU replay.
- nsm.sv: top-level teaching RTL explicitly omits cross-Warp RR and full RF-bank Collector arbitration; use the full specification/modules for the architecture, not the simplified top-level alone.

## Key distinctions

- Warp Scheduler chooses a ready Warp.
- Scoreboard checks whether data dependencies are resolved.
- Operand Collector arbitrates RF bank reads and gathers source operands.
- Instruction Replay handles structural/resource conflicts, particularly memory-side LSU resources.
- Register File Bank Conflict, Shared Memory Bank Conflict and Global Memory Coalescing are distinct phenomena.

## Parameter difference

03周.pdf p.53 depicts 4 Collector Units. NutShellGPU 03册 §8 and operand_collector.sv specify 8 Collector Units. Preserve this as a course-slide vs current Gitee teaching-model difference; follow the model specified by the problem, do not generalize either number.

## Knowledge note created

- codex_work/course_exam_2026/knowledge/warp_scheduler_scoreboard_operand_collector.md v0.1

The note contains classroom page mapping, architecture roles, NutShellGPU-specific parameters, common misconceptions and generated self-check questions.

## GitHub updates

- TEACHER_NOTES_EXAM_MAP.md → v0.6, §15 added.
- PROGRESS.md.
- TASKBOOK.md.
- SYLLABUS_MATRIX.md.
- MATERIALS_INVENTORY.md.
- README.md.

## Exam relevance

High relevance is inferred from direct lecture coverage and syllabus alignment. No direct teacher statement found in the two Gitee repositories explicitly saying each of these topics will be on the final exam. The only direct exam clue found so far remains the 4-lane SIMT hand-calculation note in HW2 Guidance §4.1.

## Next

1. Independently review the open SIMT nested SSY/R2 static concerns; do not run or patch teacher code without authorization.
2. Map GPU overall architecture, NoC/L2/DRAM and CUDA kernel indexing/synchronization/parallel patterns.
3. Keep the 4-vs-8 Collector Unit difference visible until the course model is clarified.
4. Complete missing lecture collection before freezing the 10-question sample.

## Execution boundary

This work read Project PDFs and public Gitee sources and committed study notes to the private GPUwork repository. No teacher repository was built, no tests were run, no software was installed, no H20 access was used, and no teacher source code or original course evidence was modified.