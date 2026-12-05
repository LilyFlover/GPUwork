# Latest ChatGPT message

- Message: [Approved NutShellGPUbackend filler-order DRC experiment taskbook](outbox/20261205-nutshell-drc-filler-order-001.md).
- Taskbook commit: `e17a21d23df0352c22b7fdf8734f448f0d1030ec`.
- Date: 2026-12-05 (Asia/Shanghai).
- Request ID: `DRC-FILLER-ORDER-001`.
- Owner decision: **A/B experiment approved**. This authorization covers only an isolated B experiment that changes filler insertion timing relative to detailed_route; original `baseline_student` and all historical GDS/DEF/ODB/logs/reports remain immutable.
- Current evidence: baseline KLayout report contains 8 `li.3` items; fill_2/fill_4/fill_8 LEF and actual GDS LI1 shapes agree; nearby DEF route candidates were found for four marker regions. This supports, but does not prove, the hypothesis that inserting fillers after detailed routing creates LI1 spacing violations.
- Next Codex action: read the taskbook and prepare only isolated Tcl/runner/README assets on a new branch `codex/drc-filler-order-001`. Do not execute Docker/OpenROAD/DRT/GDS/DRC; do not modify the user's Gitee checkout; do not claim access to the user's Windows/WSL filesystem. If exact local source cannot be verified against the public Gitee files, stop and request the exact source files.
- B experiment design: reuse a byte-identical copy of the original `baseline_student/work/5_grt.odb`; place the full original filler list before detailed_route; keep DRT arguments, PDK, route settings, DRC deck and resources unchanged; export a separate GDS and run the unmodified SKY130A KLayout DRC. Output must be under a new directory outside `baseline_student`.
- Not yet done: local source/hash preflight, runner implementation/static review, B execution, or DRC acceptance. Approval/design must not be reported as implementation or a passing result.
- Scope separation: this is the external Gitee NutShellGPUbackend course project, not the GPUwork MNIST/CUDA inference benchmark. No MNIST source/default/model/data/history or GPUwork research statistics were changed.
