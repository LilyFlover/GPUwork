# 4-lane SIMT study note and classroom slide mapping

- Date: 2026-12-05 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Request ID: GPU-EXAM-KB-SIMT-4LANE-003
- Status: worked specification note and lecture-page mapping committed; implementation-level nested-stack questions remain open.

## Sources reopened

### Teacher Gitee sources

- NutShellGPUbackend / GuidanceHW2Basic.md §4.1: explicit direct exam clue — 4-lane SIMT width is structurally the same as the final-exam 4-lane hand-calculation question.
- NutShellGPU / NutShellGPU_spec/03_NSM_SIMT核心微结构.md §§4.1–4.7: StackEntry, SSY, BRA divergence, path reorder, R1/R2, EXIT, and A/B/F/C/D/E/G masks.
- NutShellGPU_hw/rtl/simt_stack.sv: SSY and advance implementation.
- NutShellGPU_sim/func/func_sim.cpp: OP_SSY, OP_BRA, and pop_reconverge.
- NutShellGPU_sim/tests/t_diverge.cpp: basic and nested divergence tests.
- NutShellGPUbackend/NutShellGPU/PROGRAMMING_GUIDE.md: exec_mask relation and textbook references.

### Course Project Sources

- 03周.pdf, PDF pp.36–48: SIMT core; pp.46–47 explain Per-Warp Reconvergence Stack, per-Warp stack ownership, mask, PC/RPC/Active Mask and a T1–T4 example.
- 9-10周.pdf, PDF pp.20–25: SIMT Stack value for nested control flow; CUDA C/PTX examples; SIMT Stack operation; reconvergence point and immediate post-dominator.
- 周05.pdf, PDF pp.4–10: Warp scheduling units, 32-thread Warp, Warp-internal SIMD execution, control-divergence definition and example.
- 11周2.pdf, PDF p.26: per-Warp SIMT Stack's implicit synchronization and thread merge at reconvergence (research-direction context).

These are PDF page numbers, not printed textbook page numbers. The PPT's T1–T4/PTX examples are not the same example as the Gitee spec's A/B/F/C/D/E/G mask sequence.

## Knowledge note created

- codex_work/course_exam_2026/knowledge/simt_branch_reconvergence_4lane.md v0.1

The note contains:
- 4-lane mask decoding (1111, 1110, 0001, 1000, 0110);
- StackEntry fields and exec_mask relation;
- SSY/BRA rules and popcount ordering;
- symbolic path/stack walkthrough;
- R1/R2 answer template;
- distinction between inner E join (mask 1110) and outer G join (mask 1111);
- generated self-check questions;
- implementation and test-evidence caveats.

## Important code-review findings (static only)

1. 03册 §4.4 specifies R1 and R2.
2. C++ FuncSim pop_reconverge contains R1 (newpc == tos.rpc && !tos.dflag) and R2 (tos.dflag && pc == tos.rpc), including the new-TOS nextpc==rpc wait condition.
3. Current RTL simt_stack.sv op_advance only visibly checks advance_newpc == stack[tos].rpc && tos != 0; it does not explicitly check the R2 condition. Its comment says R2 is handled on a later parent advance, but the visible branch does not implement that predicate. This is a spec/RTL mismatch to investigate, not a confirmed project-wide defect.
4. Both C++ OP_SSY and RTL op_ssy push a new PC+8 frame but do not visibly advance the lower frame's nextpc. In a nested case, after the inner parent pops, the lower frame must resume after SSY. This is a static concern; no runtime failure has been demonstrated.
5. test_nested_divergence in t_diverge.cpp only checks stack depth >=3 if sync succeeds; if sync returns an error, the test counts error detection as a pass. It does not prove successful completion or the exact R1/R2 trace.
6. The 4-lane A/B/F/C/D/E/G mask sequence is specified as a forced test pattern in 03册 §4.7; the retrieved C++ nested test uses 32 lanes and is not the same exact test.

## GitHub updates

New:
- codex_work/course_exam_2026/knowledge/simt_branch_reconvergence_4lane.md
- codex_work/coordination/outbox/20261205-4lane-simt-note-and-classroom-mapping.md

Updated:
- codex_work/course_exam_2026/TEACHER_NOTES_EXAM_MAP.md → v0.3
- codex_work/course_exam_2026/PROGRESS.md
- codex_work/course_exam_2026/TASKBOOK.md
- codex_work/course_exam_2026/README.md
- codex_work/course_exam_2026/SYLLABUS_MATRIX.md
- codex_work/course_exam_2026/MATERIALS_INVENTORY.md

## Next

1. Continue static cross-check of the FuncSim/CycleSim/RTL nested SSY and R2 state transitions; do not patch the teacher repository.
2. If the ambiguity can be resolved from current sources, revise the symbolic trace and add a clearly labelled generated unit-test design (not executed).
3. Continue classroom-PDF page mapping for the other high-priority syllabus topics.
4. Only after the source review is stable, build the 10-question sample and proceed to LM Studio local-model testing.

## Execution boundary

This work read Project PDFs and public Gitee sources and committed study documentation to the private GPUwork GitHub repository. No teacher repository was cloned or built, no tests were run, no software was installed, no H20 access was used, and no source code or original course evidence was modified.

## Addendum — deeper static trace

- CycleSim writeback_tick calls func.execute_inst, so it reuses FuncSim's instruction semantics and is not an independent SIMT Stack validation.
- In t_diverge.cpp, the outer test branch at PC 0x20 has equal 16/16 odd/even masks. The tie rule leaves taken (odd lanes) on top; the even path later reaches inner SSY at PC 0x40, join PC 0x60.
- FuncSim OP_SSY creates a new frame with nextpc=0x48 but does not visibly advance the lower even-path frame. After inner R2 at PC 0x60, pop_reconverge also does not update a middle frame's nextpc. Static trace therefore suggests the lower frame may still point to 0x40 and re-execute SSY instead of continuing to 0x78.
- This is a concrete static concern, not a runtime-confirmed bug. No tests were run and no teacher code was changed.
- Updated knowledge note to v0.2 and teacher map to v0.4; see TEACHER_NOTES_EXAM_MAP.md §13 and knowledge/simt_branch_reconvergence_4lane.md §8.6–8.7.