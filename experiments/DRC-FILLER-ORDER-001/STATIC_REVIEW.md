# 上传版 A 源码与 B 改动静态审查

来源为负责人上传的 `NutShellGPUbackend_flow_20261205_155457.zip`，ZIP SHA256 为 `d2189200e4663256bea81b0cf45bf07de8d94e42e0e332bc3f4bc5f4bd051069`。声明的 A 源码提交为 `d832f3b098ce9b6c016bac0ff02836f5a28f78eb`。ZIP 内 `flow/docker_run.sh` 的哈希与负责人提供的 `f42de4e5a541db0e79fd54d622817bc38e4e32dc1ebed596217a1d5ab580c676` 一致，生成 Docker env-file 的输入确实是 `$HOST_REPO/flow/env.config`。a-flow.sha256 记录 ZIP 中全量 flow 文件。提交关系及 A 实机输入身份依赖负责人提供的 Git 和原始运行证据；本次直接审查 ZIP 字节。

| 阶段 | 上传版 A | B |
| --- | --- | --- |
| DRT 输入和参数 | config.tcl 加载 5_grt.odb、Liberty、SDC；`-output_drc … -verbose 1`；学生基线默认迭代上限 | 同一配置和 ODB 副本、同一参数与默认迭代，单独存报告 |
| Filler / placement | DRT 后按 fill_8、fill_4、fill_2、fill_1 插入，然后检查 placement | 同一完整 list 单参数调用提前到 DRT 前，增加前置检查并保留后置检查。Tcl 捕获 placement 命令错误、立即停止；实际版本的检查日志仍要验收 |
| GDS | 09_write_gds.tcl 导出 DEF / V / CDL；由 s09 的 LEF 选择、原 .lyt 生成器和 def2stream.py 合并标准单元 GDS | 直接复用同样的导出和合并脚本、参数和库选择。正式检查使用未标注的完整 GDS。脚本检查 GDS 存在、命令退出状态和 stream 错误日志 |
| KLayout | 用原 sky130A.lydrc 和全芯片输入，阈值 li.3 为 0.17 µm，deck 自带 cell5 例外 | 相同 deck 字节和调用参数，汇总所有类别。原 FEOL=false、BEOL=true、OFFGRID=true 不动 |
| 流程隔离 | 原 wrapper 运行 run_all，含旧设计产物的清理分支与按 tag 跳过逻辑 | 显式调用各阶段并写入新目录。原仓库只读挂载。使用同一镜像 ID/PDK 和 CPU/内存限制 |

A 的后插 filler 可能将原先不在 DRT 数据库中的 LI1 引入既有布线旁。B 是最小的物理变量改动。LEF/GDS 尺寸一致和 2 µm 内的候选网络支持这一假设，但尚缺 marker 两侧 polygon 的精确归属，以及该镜像内 TritonRoute 是否按所需规则使用 filler 抽象的运行证据。如果 B 的路由 DRV 清零但 KLayout 仍报 li.3，应先逐个将 edge pair 映射到 filler GDS 与 B route polygon，核对层、朝向、距离和 DRT 对 filler PIN/OBS 的处理。若确认障碍抽象缺失，再独立设计仅对涉事几何添加 router-visible 约束的下一轮；不与本次添加顺序变更叠加，也不编辑 deck 提取 0 items。

静态检查范围为脚本语法、Tcl 变更 diff、原配置/导出/DRC 调用参数核对、ZIP 源码 SHA256。没有启动 Docker、OpenROAD、KLayout 或实验脚本，也没有访问本地 Windows/WSL。没有 B 组 DRC 计数或连通性结论。
