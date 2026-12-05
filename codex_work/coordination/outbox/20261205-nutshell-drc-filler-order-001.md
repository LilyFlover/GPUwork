# Taskbook — DRC-FILLER-ORDER-001
## NutShellGPUbackend：验证 filler 插入时机是否导致 LI1 spacing DRC

- Date: 2026-12-05 (Asia/Shanghai)
- Owner authorization: 用户在本次对话明确批准 A/B 实验。
- Target repository: 外部 Gitee 仓库 `gpuap/NutShellGPUbackend`
- Owner's local checkout: `/mnt/e/0_Venus/GPU_couse/GPU2/NutShellGPUbackend`
- Experiment ID: `DRC-FILLER-ORDER-001`
- Status: **设计/实验脚本准备已授权；尚未执行 B 实验；没有修复结论。**

> 本任务属于课程大作业二的 NutShellGPUbackend 物理设计工作，不是 GPUwork 中 MNIST/CUDA 推理性能实验。不得把两者的代码、基线或实验统计混合。本任务书放在 GPUwork 仅用于 ChatGPT ↔ Codex 交接；不因此修改 GPUwork 的 MNIST 源码、默认配置、模型、数据、历史证据或其 PROJECT_STATUS / RESEARCH_LOG 研究事实。

## 1. 目标与验收

验证以下假设：

> 在现有流程中，TritonRoute detailed_route 先完成，而 filler cells 后插入。由于 filler 的 LEF OBS / GDS LI1 图形在 detailed_route 时尚未进入数据库，部分已生成的 LI1 route 与后插入 filler 的 LI1 图形间距不足。若在 detailed_route 前插入相同 filler，router 能否避开这些障碍并使最终 foundry DRC 清零？

主要验收：
1. 使用原始 SKY130A KLayout DRC deck，不屏蔽、不修改任何规则。
2. 最终完整 GDS 的 KLayout DRC 报告为 **0 items（所有规则，不只是 li.3）**。
3. TritonRoute detailed-route 结束日志/route DRC 报告无未解决 routing violations；如不能达到，完整记录，不宣称通过。
4. 实验 GDS、DEF、ODB、DRC 报告、日志和 SHA256 一一对应同一次 B 运行。
5. 原始 `baseline_student` 下任何文件均不得修改、覆盖、删除。

## 2. 已有 A 基线证据（来自用户终端输出）

- 原始 GDS：`baseline_student/gds/NutShellGPUbackend.gds`
  - SHA256: `beb4413aa491aa23a7dba33be3d7a83d1dae125e7222459bd68a0de6c15d7e4d`
- Annotated GDS SHA256: `591f8054e3a515132ca158c40b798557c114a70de109b52e6f60a062098b3111`
- KLayout 报告：`baseline_student/rpt/drc_klayout.lyrdb`
  - 用户读取到 8 个 `<item>`，全部 category 为 `li.3`。
  - `li.3` 最小间距要求 0.17 μm。
- 原始最终 DEF：`baseline_student/def/final.def`，约 42 MB；COMPONENTS 119671。
- DEF filler 实例统计：总计 82,888：
  - fill_8 47,625；fill_2 13,204；fill_4 8,282；fill_1 13,777。
- 用户检查 PDK LEF 与标准单元 GDS，fill_2 / fill_4 / fill_8 的 LI1 几何一致：
  - fill_2: (0,-0.085)-(0.920,0.085)，以及 (0,2.635)-(0.920,2.805) μm。
  - fill_4: (0,-0.085)-(1.840,0.085)，以及 (0,2.635)-(1.840,2.805) μm。
  - fill_8: (0,-0.085)-(3.680,0.085)，以及 (0,2.635)-(3.680,2.805) μm。
  - 三种 LEF ORIGIN 均为 (0,0)，高度 2.72 μm。
- 8 个 DRC items 分布在 4 个位置（每处两条 edge-pair 记录）：
  - fill_8 A：instance 在 KLayout 中显示为 `sky130_fd_sc_hd__fill_8 at m0 327.52000,206.72000`。
  - fill_4：`sky130_fd_sc_hd__fill_4 at r0 368.00000,772.48000`。
  - fill_2：`sky130_fd_sc_hd__fill_2 at r0 593.40000,10.88000`。
  - fill_8 B：`sky130_fd_sc_hd__fill_8 at m0 805.00000,206.72000`。
- DEF 周边 LI1 route 搜索（2 μm 搜索窗口，属于候选定位，不应当单独视作完整几何证明）找到网络候选：
  - fill_8 A: `u_nsm/exec_result[30]`
  - fill_4: `imem_data[63]`
  - fill_2: `u_nsm/u_simt_stack/_04637_`
  - fill_8 B: `clknet_9_187_0_clk`
- 对应的 LI1 route 中心线附近坐标与 marker 相符；完整 DRC edge-pair 与 route polygon 的精确对应仍应在实验审查时保留为证据，不应把 2 μm 搜索候选误写成精确 polygon match。

## 3. 已检查的流程事实（Gitee main 只读源码）

以下 URL 是 2026-12-05 本次只读检查的公开源文件入口；**执行前仍须对照用户本地 checkout 的 Git 状态与 SHA256**，不可假定本地文件与远端 main 完全一致。

- `flow/06_detail_route.tcl`：
  - `or_load_db $D_WORK/5_grt.odb`
  - `detailed_route {*}$drt_args`
  - 随后 `filler_placement $FILL_CELLS`
  - `check_placement -verbose`
  - 输出 `6_route.odb` 与 route DEF。
  - URL: https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/06_detail_route.tcl
- `flow/config.tcl`：`FILL_CELLS` 顺序为 fill_8、fill_4、fill_2、fill_1。
  - URL: https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/config.tcl
- `flow/drc/sky130A.lydrc`：`not_in_cell5_li.space(0.17, euclidian).output("li.3", ...)`；该检查排除指定 cell5 宏，其余 LI polygon（包括 filler GDS LI1）参与 li.3 检查。
  - URL: https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/drc/sky130A.lydrc
- `flow/run_all.sh`：按 s01…s09 顺序执行；`ONLY` 会令每个 run_timed tag 独立跳过。s09 内含 write_def / lyt_tech / gds_stream 多个 tag，因此不能简单用 `ONLY=detail_route` 后期待同一次 run_all 自动完成 GDS 导出；应使用独立、显式的实验 runner。
  - URL: https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/run_all.sh
- `flow/docker_run.sh`：将本地仓库挂载到容器 `/work`，按配置限制 2 CPU / 9 GB。
  - URL: https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/docker_run.sh
- `flow/env.config`：镜像 `efabless/openlane:2024.09.22`，PDK `sky130A`，`FLOW_THREADS=2`、`MEM_LIMIT_GB=9`；注释称完整设计通常需要 32 GB+，但用户当前 baseline 实际完成过流程，B 实验仍须检查可用磁盘/内存并监控资源。
  - URL: https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/env.config
- `flow/09_write_gds.tcl` 与 `run_all.sh` 的 s09：先从 route ODB 导出 final.def / final.v / final.cdl，再用 KLayout `def2stream.py` 合并标准单元 GDS 生成最终 GDS。
  - URL: https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/09_write_gds.tcl

## 4. A/B 设计：唯一自变量为 filler 插入时机

### A — 已完成的原始基线
- 输入为原始 `baseline_student/work/5_grt.odb`。
- 当前原始流程：detailed_route → filler_placement。
- 已有 GDS / DRC 结果作为 A 组历史证据；不重新运行 A，不覆盖它。

### B — 新实验
- 输入必须是与 A 相同的原始 `5_grt.odb` 的字节级副本；运行前记录源文件与副本 SHA256 并确认相同。
- 所有输出写入新的唯一目录，例如：
  `experiments/DRC-FILLER-ORDER-001-B/`
  （必须在 `baseline_student/` 之外）。
- 新增实验 Tcl，不修改原始 `flow/06_detail_route.tcl`：
  1. source 原始 `flow/config.tcl` 并加载同一个 `5_grt.odb`。
  2. 调用同一完整 filler list：`filler_placement $FILL_CELLS`（不得只放 fill_2/4/8，不得省略 fill_1）。
  3. 记录 filler_placement 后的 placement 检查结果。
  4. 使用与 A 完全相同的 `drt_args` 和默认迭代上限（`DRT_END_ITER` 保持未设置），执行 `detailed_route`。
  5. 再次 `check_placement -verbose`。
  6. 将 ODB / DEF 写入 B 专属目录。
- B 运行不得改变 RTL、综合参数、placement、CTS、global route、route layers、DRT 参数、PDK、KLayout DRC deck、线程数或容器资源限制。唯一实验变量为 filler placement 相对于 detailed_route 的先后顺序。
- 不重新运行 synth / floorplan / placement / CTS / global route；复用同一个 5_grt.odb，以隔离自变量。
- 在开始昂贵 DRT 前，必须完成 preflight：本地源文件 Git 状态和 SHA256、镜像 tag/digest、输入 ODB hash、输出目录不存在、可用磁盘空间、Docker 资源、PDK 文件存在。
- 复制输入 ODB 可能需要额外磁盘空间；如果空间不足，先停下并回报，不得通过覆盖/移动原始 ODB 解决。

## 5. B 的 GDS 与 DRC 后处理

只为本任务生成 GDS 与完整 KLayout DRC；无需为本任务重跑 RCX、STA 或 LVS（除非后续另行授权）。

- 用 B 的 `6_route.odb` 执行原始 `flow/09_write_gds.tcl`，但将 `BASELINE_DIR`、`WORK_DIR` 指向 B 专属目录。
- 用原始 `flow/util/generate_klayout_tech.py`、`flow/klayout/sky130A.lyt`、同一 PDK tech LEF / cell LEF 生成实验 tech 文件。
- 用原始 `flow/util/def2stream.py`、同一标准单元 GDS 和 B 的 `final.def` 生成 B GDS。
- 对 B GDS 运行原始 `flow/drc/sky130A.lydrc`，报告写入 B 专属 `rpt/drc_klayout.lyrdb`。
- 只读提取 XML 总 item 数和 category 分布；确认 DRC 报告完整生成且 GDS 非空。
- 保存 B 的 route log、route DRC、check_placement 输出、final.def、GDS、KLayout report、输入/输出 SHA256、版本与命令记录。
- 不生成或覆盖原始 `baseline_student` 中任何文件。

## 6. 停止条件与结果解释

- 输入 `5_grt.odb` 缺失、来源/hash 不确定、源代码与本地 checkout 不一致且未核对、实验目录已存在、空间不足、PDK/工具缺失：**不运行，先报告**。
- filler_placement 失败或 placement 检查显示无法接受的重叠/合法性问题：停止 B，不进入昂贵 DRT。
- DRT 失败、OOM、超时或未正常写出 ODB：保留所有部分日志/文件，不覆盖，不自动重跑；报告为 incomplete/failed。
- 若 DRT 成功但最终 KLayout DRC 仍有 items：实验未通过；分类全部新旧 DRC，不能只看 li.3。
- 若 KLayout DRC 为 0 items：仅说明 B 候选通过该 DRC deck。仍需检查 route DRV、placement、GDS/DEF/ODB 哈希链与电路连通性风险，再由用户决定是否把 B 作为提交候选；不得自动替换 A 或宣布课程最终验收。
- 如果 B 未消除 li.3，当前“插入顺序是根因”的假设应被否定或降级；下一轮只设计新的单变量实验，不连续叠加改动。

## 7. 保护边界

- 不修改、删除、重生成或覆盖 `baseline_student`、原始 GDS/DEF/ODB、历史 logs、KLayout report、用户截图。
- 不修改原始 `flow/06_detail_route.tcl`、`flow/config.tcl`、`flow/env.config`、DRC deck 或 PDK。
- 不屏蔽任何 DRC rule，不删除 filler，不改变 filler 类型列表，不修改 RTL/参数/模型。
- 不运行完整 `run_all.sh` 以免误触发从头/断点续跑；使用新建的显式实验 runner。
- Codex 云端不能访问用户 Windows/WSL 本地文件系统，也不能运行用户的 Docker Desktop。不得声称检查或执行了本地文件。
- Codex 可在独立 GitHub 分支准备实验 Tcl/runner/README 和静态审查；不得提交到 Gitee、不得改本地仓库、不得启动 Docker/DRT/GDS/DRC 运行。实际运行由用户在本机明确发起。
- 若 Codex 无法读取 Gitee 公开源或无法确认本地源与公开源一致，必须停止并向用户索取需要的精确源文件；不猜测、不替代。

## 8. Codex 交付要求

在新分支 `codex/drc-filler-order-001` 上，仅交付独立实验资产：
- `06_detail_route_filler_first.tcl`
- 一个安全的容器内/宿主机实验 runner（或等效的最小脚本组合）
- `README.md`：明确预检、启动命令、监控、输出位置、失败恢复和验收方法
- 静态审查记录：证明除 filler 插入时机外没有改变 DRT 参数/PDK/DRC deck/其他设计输入。

要求：
- 新脚本必须拒绝目标输出目录已存在，避免覆盖。
- 运行前记录 `git rev-parse HEAD`、`git status --short`、相关源文件 SHA256、镜像 ID/digest、`5_grt.odb` SHA256、资源信息。
- B 输入 ODB 必须复制到新目录并校验 SHA256；不得在原 ODB 上写入。
- 不得调用 `run_all.sh` 的错误续跑路径；不得复用原 `BASELINE_DIR` 或 `WORK_DIR`。
- 不得自动启动运行；仅交付可审查脚本和本地运行说明。
- 交付报告明确哪些文件来自 Gitee main、哪些仍需用户本地核验。

## 9. 参考源码

- https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/06_detail_route.tcl
- https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/config.tcl
- https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/env.config
- https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/docker_run.sh
- https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/run_all.sh
- https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/09_write_gds.tcl
- https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/util/def2stream.py
- https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/util/generate_klayout_tech.py
- https://gitee.com/gpuap/NutShellGPUbackend/raw/main/flow/drc/sky130A.lydrc

## 10. 交付状态

当前已完成：
- A 基线 DRC 8 个 li.3 items 的证据整理。
- filler LEF/GDS LI1 几何核对。
- 周边 DEF LI1 route 网络候选定位。
- B 实验设计和 owner approval。

尚未完成：
- 本地 checkout source hash/preflight。
- B runner 的实现与静态审查。
- B 实验运行。
- B GDS / KLayout DRC 验收。

不得把“已批准/已设计”写成“已实现/已运行/已通过”。
