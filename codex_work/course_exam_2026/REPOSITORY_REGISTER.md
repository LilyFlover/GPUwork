# 教师 Gitee 项目参考资料登记

检索日期：2026-12-05。两个项目均来自课程教师赵地的 Gitee 组织主页；该主页列出 NutShellGPU 与 NutShellGPUbackend 两个仓库。项目用途不同，知识库中应分别标注，不要将其误当作同一个 CUDA 运行时项目。

## 1. NutShellGPU

- 仓库：https://gitee.com/gpuap/nutshellgpu
- 当前读取分支：master
- 当前 README 标注版本：1.4（2026-12-05 访问时页面显示）
- 许可：Mulan PSL v2
- 定位：教学级 GPU 硬件仿真器与模拟器，使用自研 NTAS1 指令集。
- 主要组成：
  - NutShellGPU_spec/：架构规格书。当前 README 列出 00–10 共 11 册。
  - NutShellGPU_sim/：C++ 功能模拟器 FuncSim 和周期模拟器 CycleSim。
  - NutShellGPU_hw/：SystemVerilog RTL 硬件模型。
  - toolchain/：Python 工具链，包括 NTCC、NTASM、NTDB、ntrun、ntruntime 和 ntsim 原生桥接。
  - examples/：SAXPY、矩阵乘、原子直方图、TinyLeNet 等示例。
  - compiler/：实验性 NutCC 路线，支持受限 C++17 子集，需单独依赖。
- 课程价值：
  - 直接对应 GPU 编程模型、Grid/CTA/Warp/Thread、ABI。
  - 通过 SIMT 栈、Scoreboard、流水线、寄存器和存储系统规格解释 GPU 微结构。
  - CycleSim 可用于讨论指令依赖、寄存器 Bank 冲突、访存时序和程序总周期。
  - NTDB 可用于源码级断点、Lane 切换、SIMT 栈与寄存器状态观察。
- 推荐优先阅读：
  1. NutShellGPU_spec/00_总览与配置参数.md
  2. NutShellGPU_spec/01_编程模型与ABI.md
  3. NutShellGPU_spec/02_NTAS1指令集手册.md
  4. NutShellGPU_spec/03_NSM_SIMT核心微结构.md
  5. NutShellGPU_spec/04_存储系统微结构.md
  6. NutShellGPU_spec/06_1.1时序与修复说明.md
  7. NutShellGPU_spec/07_程序总时间测量.md
  8. NutShellGPU_spec/08_Toolchain使用手册.md
  9. examples/toolchain/ 中的 SAXPY、矩阵乘和 LeNet 教学示例。
- 重要边界：
  - 这是课程自研的教学 GPU 架构与模拟环境，不等同于 NVIDIA GPU、CUDA Runtime 或某一款真实 GPU 的完整硬件实现。
  - FuncSim/CycleSim 可在没有 NVIDIA GPU 的情况下用于功能/周期模拟；CUDA 对照路径另需 NVIDIA GPU 和 NVRTC。
  - README 中主工具链环境：Python 3.10+、C++17 编译器；CMake 3.16+ 是可选构建方式；NumPy 用于 LeNet 示例和模型验证。
  - 实验性 NutCC 分支单独要求 Python 3.9+、Git、LLVM Clang 18.1.x；Windows 路线建议 WSL。不要为了普通考试资料索引安装 NutCC。
- 参考资料优先级：高。它是理解课程 GPU 架构和编程的具体教学案例，但考试表述仍以教师大纲/课堂讲义为准。

## 2. NutShellGPUbackend

- 仓库：https://gitee.com/gpuap/NutShellGPUbackend
- 当前读取分支：main
- README 标注流程版本：1.0
- 许可：Mulan PSL v2
- 定位：基于 NutShellGPU RTL 的 OpenROAD RTL→GDSII 物理设计流程。
- 主要内容：
  - NutShellGPU/：该流程使用的 RTL、模拟器与规格材料副本。
  - flow/：综合、Floorplan、Placement、CTS、Global/Detail Route、寄生参数提取、STA、GDS、DRC/LVS 等脚本。
  - OpenROAD、OpenROAD-flow-scripts、Yosys、Magic、Netgen、SkyWater130/sky130 等工具源码或参考树。
  - GuidanceHW2Basic.md、实验指南.md、Proposal.md、GPU加速实施手册.md、OpenROAD模块加速方法学.md 等课程文档。
- 课程价值：
  - 作为 GPU 微结构 RTL 实现与物理设计案例。
  - 帮助理解模块层次、综合映射、面积/时序、布局布线、DRC/LVS 和 Profiling。
  - 适合解释理论架构如何落实为 RTL 与物理版图。
- 推荐优先阅读：
  1. GuidanceHW2Basic.md（课程基础题要求；仅在相关复习范围内使用）
  2. Proposal.md
  3. OpenROAD模块加速方法学.md
  4. GPU加速实施手册.md
  5. 实验指南.md
  6. flow/ 中与综合、布局、布线、STA、DRC/LVS 对应的脚本
  7. NutShellGPU/ 中与 NSM、Scoreboard、SIMT Stack 直接相关的 RTL
- 重要边界：
  - 该项目重点是 RTL→GDS 的 OpenROAD 物理设计流程，不是第二个 CUDA 编程框架。
  - README 的学生流程以 Docker 容器为主要运行环境，OpenROAD/Yosys/Magic/Netgen/sky130 等依赖封装在镜像或仓库自带资源中；按项目 README 准备对应 OpenLane 镜像。
  - 本轮仅检查了仓库说明和目录，不重新构建、不运行流程。
  - 用户此前已为课程 HW2 配置 WSL2、Docker Desktop、OpenLane 2024.09.22 镜像及 Yosys/OpenROAD/Magic/Netgen/KLayout 环境，并完成过基础流程。因此当前不建议重复安装；若要重跑，先核对 Docker 镜像 tag、仓库版本和既有输出目录。
- 参考资料优先级：中高。适合作为架构实现、数字后端和物理设计案例；考试复习不应把大量 OpenROAD/PDK 工具源码当作核心语料。

## 3. 两仓库的关系与去重

- NutShellGPU 是主教学架构/模拟器仓库。
- NutShellGPUbackend 中包含 NutShellGPU/ 子目录，作为物理设计流程使用的设计副本。
- 对架构规格和工具链，以主仓库 NutShellGPU 为规范来源。
- 对 RTL→GDS 流程，以 NutShellGPUbackend 的 flow/ 和课程文档为来源。
- 避免将 backend 内嵌的 NutShellGPU 副本与主仓库重复索引；如果内容不同，记录各自分支、版本、提交和文件 SHA256，再判断是否为版本差异。

## 4. 离线知识库建议纳入范围

**建议纳入：**

- 两个仓库的 README、CHANGELOG、架构规格文档和课程指导文档。
- NutShellGPU 的少量代表性示例（SAXPY、矩阵乘、原子直方图、LeNet）。
- 与考试知识点直接相关的 SystemVerilog RTL、模拟器关键模块、工具链接口和 flow 脚本。
- 对关键代码建立路径、函数/模块名、行号和 commit 引用。

**不建议整库灌入：**

- OpenROAD/Yosys/Magic/Netgen/ORFS 等大型上游工具源码全量。
- Sky130 PDK 的工艺库、版图库、LEF/GDS 等大体积二进制资产。
- 无关构建产物、缓存、完整 run 输出、重复网表和日志。
- 这类内容规模大且不一定帮助考试检索，容易挤占小模型上下文和向量索引。

## 5. 运行环境要求汇总

| 用途 | NutShellGPU | NutShellGPUbackend |
|---|---|---|
| 仅阅读网页/索引文本 | 不需要安装项目工具链 | 不需要安装 EDA 工具 |
| 克隆源码 | Git | Git |
| 普通教学模拟 | Python 3.10+、C++17 编译器；CMake 可选 | Docker + 项目镜像 |
| LeNet 示例 | 额外需要 NumPy | 不适用 |
| CUDA 对照 | NVIDIA GPU + NVRTC | 不属于常规 RTL→GDS 流程要求 |
| 实验性 NutCC | Python 3.9+、Git、LLVM Clang 18.1.x | 不适用 |

Git 已在用户既有 Windows 工作流中安装；不需要 Gitee 专用桌面客户端。当前阶段无需为知识库额外安装上述项目依赖。

## 6. 版本与来源追踪

知识库导入每份仓库资料时记录：

- 仓库 URL、分支、commit SHA、访问日期。
- 原始文件相对路径、文件 SHA256。
- 对应课程周次/知识域。
- 文件类型（Markdown、PDF、Python、C++、SystemVerilog、TCL、Shell 等）。
- 是否纳入离线语料、是否需要人工整理。
- 如上游更新，先比较 diff，再更新知识笔记和索引；不要静默覆盖旧版本。

考试前应将选定版本的必要资料保存到本地离线语料。考试期间不得依赖 Gitee 在线访问。

## 7. 教师批注与考试映射

- 详细的教师文档强调、明确考试提示、知识点映射、优先级推断和排除规则见 [TEACHER_NOTES_EXAM_MAP.md](TEACHER_NOTES_EXAM_MAP.md)。
- 直接考试提示：NutShellGPUbackend 的 GuidanceHW2Basic.md §4.1 明确把 4-lane SIMT 规格与期末 4-lane 手算题联系起来。
- 对应架构材料：NutShellGPU 的 03_NSM_SIMT核心微结构.md §4.7 有 4-lane 嵌套分支/SIMT Stack 示例。
- 不要把 HW2 的 SIMT Stack Depth=8 误当作期末考试题固定参数。
- 03/04 册的【F】是功能模拟器实现语义标记，不是考试重点标签。
- 文件 GPU加速实施手册.md 的文档头标记为教师/助教内部资料，明确要求不进入学生仓库；因此不纳入本考试知识库。
- 目前仅完成文档首轮审阅；RTL 注释、完整 commit diff 与公开 PR/Issue 评论尚待第二轮。