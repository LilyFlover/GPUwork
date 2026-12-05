# Teacher Gitee source-comment review — selected NutShellGPU RTL

- Date: 2026-12-05 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Request ID: GPU-EXAM-KB-TEACHER-RTL-002
- Status: selected key RTL teaching comments and the nested programming guide reviewed; broader source/commit/PR review remains pending.

## Sources reviewed

- NutShellGPU_hw/rtl/simt_stack.sv
- NutShellGPU_hw/rtl/scoreboard.sv
- NutShellGPU_hw/rtl/operand_collector.sv
- NutShellGPU_hw/rtl/nsm.sv
- NutShellGPU_hw/rtl/l1d.sv
- NutShellGPU_hw/rtl/dram_ctrl.sv
- NutShellGPUbackend/NutShellGPU/PROGRAMMING_GUIDE.md
- NutShellGPU_spec/03_NSM_SIMT核心微结构.md §§4.2–4.7

The NutShellGPU RTL directory page shows the selected files under the 1.4 update commit 7e7dcd5d255f3ba1dcf9f66ad21e2624c29d0326. The HW2 guide is a Zhao Di-authored document (Gitee page metadata).

## Main teaching notes extracted

1. SIMT Stack: post-dominator/IPDOM, compiler-emitted SSY, taken/fall path masks, path reordering, nested reconvergence and pre-Volta SIMT deadlock.
2. Scoreboard: tracks outstanding destination registers; depvec==0 gates issue; 4 entries/warp are explained in relation to the model's SP 4-cycle dependency window; RAW/WAW/WAR are covered.
3. Operand Collector: 4 single-port RF banks + 8 collector units; one bank reserved for writeback, up to three for reads; RF bank conflicts are absorbed as delay, while LSU memory-side resource problems can trigger replay without stalling other Warps.
4. nsm.sv explicitly documents its own teaching simplifications: one Warp serviced at a time, no cross-Warp round-robin scheduler, simplified RF read, I-cache hit-only, BRA treated as uniform, L1D not driven. Do not mistake this top-level RTL for the full architecture specification.
5. l1d.sv: accept/replay/miss semantics, non-stalling LSU interface, and cross-NSM L1D coherence limitation.
6. dram_ctrl.sv: FR-FCFS, row-hit priority, per-bank row state and shared channel bus.
7. PROGRAMMING_GUIDE.md supplies textbook references (these are textbook pages, not lecture-slide pages) and the exec_mask relation: tos.mask & guard_mask & lane_valid.

## Interpretation

- The selected code comments add useful “why” explanations to the architecture specs and should be indexed as teacher-repository annotations.
- The strongest explicit exam clue remains HW2 Guidance §4.1: 4-lane SIMT width is structurally the same as the final-exam 4-lane hand calculation.
- 03 §4.7's 4-lane nested branch example is a corresponding practice source, not confirmed as the exam's exact question.
- NutShellGPU's numeric values and simplifications must remain model-labelled.
- The remaining RTL files, FuncSim/CycleSim, complete commit history and public PR/Issue discussions have not yet been systematically checked.

## GitHub updates

- TEACHER_NOTES_EXAM_MAP.md advanced to v0.2 with §§8–10.
- PROGRESS.md updated to reflect key RTL comment review.
- TASKBOOK.md status and next steps updated.
- README.md and MATERIALS_INVENTORY.md updated.
- CHATGPT_LATEST.md will point to this handoff.

## Next

Create a worked 4-lane SIMT branch/reconvergence note from the exact §4.2–4.7 rules and the teacher's 4-lane test pattern. Clearly label it as a generated teaching exercise, not an official exam question. Then cross-check remaining RTL and C++ simulator behavior.