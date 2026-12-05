# DRC-FILLER-ORDER-001

B 组把 A 组完整的 filler placement 移到 TritonRoute 之前，再用同一 deck 检查最终完整 GDS。目标是让 router 在生成和修复 LI1 几何时看到 filler 的布置。0 items 是验收标准，当前没有 B 实测结果。

本目录基于负责人上传的 A 组 flow ZIP。请将整个目录下载到 WSL 可读的位置。启动前从 A 的原始记录核实同一次运行的 `baseline_student/work/5_grt.odb` SHA256 和容器镜像 ID。现存镜像 tag 可能指向其他镜像。若 A 的镜像 ID 未留档，先从 A 的运行环境记录或镜像归档核实，再启动。脚本要求本地 NutShellGPUbackend 的 HEAD 为 `d832f3b098ce9b6c016bac0ff02836f5a28f78eb`，并逐文件比对上传包，包含已确认的 `docker_run.sh` 本地改动。

以下命令留给负责人在 WSL 手动执行。选择一个父目录已存在、空间充足的新输出路径。实际推荐预留远多于脚本的最低检查量，DRT 仍可能用尽 9 GiB 限额。

```bash
bash /path/to/DRC-FILLER-ORDER-001/run_b.sh \
  /mnt/e/0_Venus/GPU_couse/GPU2/NutShellGPUbackend \
  /path/to/experiments/DRC-FILLER-ORDER-001-B-unique \
  "$A_5_GRT_SHA256" "$A_IMAGE_ID"
```

容器以只读方式挂载 NutShellGPUbackend 仓库，只有新实验目录单独映射为可写。沿用 2 CPU、9 GiB 内存和 9 GiB memory-swap。镜像以本地 ID 启动。预检记录 Git 状态、源码和 PDK 文件哈希、镜像 ID/digest、资源信息、原始 ODB 和副本校验。容器在昂贵 DRT 前检查工具、PDK 文件和副本。运行中使用另一终端查看 `docker stats "$(cat "$OUT/container-name.txt")"` 和 `tail -f "$OUT/logs/detail_route.log"`，其中 OUT 为实际输出目录。

失败时保留整个目录。检查 `host.log`、`exit_code`、`logs/*.log`、`logs/*.exit`。异常中断后若缺少状态文件，也按未完成处理。原路径只能用于读取证据。需要再次试验时，先核实故障原因并为另一次运行指定新路径。

验收同一次 B 运行的记录：

1. `cd "$OUT" && sha256sum -c outputs.sha256`。核对输入 ODB 哈希、镜像、源码/PDK 记录、路由 ODB、最终 DEF 和完整 GDS/DRC 报告。
2. 检查 DRT 日志中的两次 placement 检查、最终 routing violations、`rpt/route_drc.rpt` 和正常结束标记。汇总器会尝试识别 DRT-0199 格式。无法解析的计数为 null，需人工核对。空报告或缺报告不足以证明路由无违例。
3. 核对 `summary.json` 中 `klayout_items == 0`，且 KLayout 报告、顶层和日志均完整。这个数统计未修改的 deck 产生的所有 items。A 版 deck 启用 BEOL/OFFGRID，FEOL 原本关闭。生产或课程若要求 FEOL 则需另行明确验收 deck，同时保留 A/B 同口径证据。
4. 比对 A/B filler 类型和合法位置，并核对四处原 marker 与 B 的真实 polygon。检查连通性和电源连接风险，再决定能否作为提交候选。当前 B runner 范围是 DRT、GDS 和原 KLayout DRC；Magic、LVS、STA、RCX 另行验收。

`exit_code=0` 表示流程生成并解析了证据。是否通过看两套 DRC 和 placement 的实际结果。若存在其他类别，一并报告；若原 `li.3` 仍存在，先判定 marker 对应哪两片实际 polygon，以及 filler 图形是否进入 DRT 的障碍/管脚模型。
