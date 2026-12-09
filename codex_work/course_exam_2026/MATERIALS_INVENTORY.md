# 原始资料清单与缺口

本清单记录本轮可见的 10 份 PDF 附件，其中 9 份与 GPU 课程直接相关，1 份主题不匹配。原始 PDF 未提交到 GitHub；9 份课程讲义已复制并处理为本地离线语料包 `GPU_Exam_Knowledge_Base_2026-12-09.zip`（SHA256：`9027d7f75a4d702f660abb3812ee9ac03cfa47556976bdd7383dd990c09916fa`）。GitHub 只登记清单与构建报告，不保存教师 PDF 二进制。

## 一、已取得文件

| 文件名 | 页数 | 主题 | 处理状态 |
|---|---:|---|---|
| 02周-2026秋.pdf | 72 | 课程介绍、GPU 简介、课程大纲、考试信息 | 纳入课程事实来源 |
| 03周.pdf | 104 | 第二课：GPU 架构简介 | 纳入 |
| 04周.pdf | 134 | 第三课：CUDA 编程（一） | 纳入 |
| 周05.pdf | 89 | 第四课：CUDA 编程（二） | 纳入；访存合并重点页 31–40 |
| 周07.pdf | 155 | 第六课：CUDA 编程（四） | 纳入 |
| 周08.pdf | 117 | 第七课：大模型的 GPU 编程 | 纳入 |
| 9-10周.pdf | 191 | 第八、九课：GPU 架构简介（二） | 纳入 |
| 11周2.pdf | 347 | 第十、十一课：GPU 架构简介（三） | 纳入；按当前原件 PDF 元数据修正页数 |
| 13、14周.pdf | 99 | 第十三、十四课：GPU 架构简介（四）；一级存储结构、Scratchpad/L1、片上互连、Memory Partition、L2 | 纳入；本次新增，不能等同于 NVIDIA 大模型 GPU 编程讲义 |\n| 01-背景介绍.pdf | 34 | 具身智能背景及趋势 | 与 GPU 课程大纲无直接关系，隔离，不进入语料 |

共取得 9 份 GPU 课程相关讲义，合计 1,308 个 PDF 物理页；另有 1 份主题不匹配文件。逐页文本、SQLite 全文索引与原始 PDF 副本已在本地离线包中建立。

## 二、重要页码索引

| 文件 | 页码 | 内容 |
|---|---:|---|
| 02周-2026秋.pdf | 5–6 | 课程周次与内容大纲 |
| 02周-2026秋.pdf | 18–19 | 期末考试时间、形式和课程评分比例 |
| 02周-2026秋.pdf | 16 | CANN 编程参考资料入口 |
| 03周.pdf | 2–3 | GPU 架构主题与《General-Purpose Graphics Processor Architectures》参考书 |
| 04周.pdf | 2 | PMPP 第 3 版参考书信息 |
| 04周.pdf | 7 起 | CUDA C、CUDA 并行模型与内存/数据局部性 |
| 周05.pdf | 2–3 | Warp、线程执行效率、访存性能、Stencil |
| 周05.pdf | 22–40 | DRAM 带宽与 Memory Coalescing；第 31–40 页为连续的访存合并讲解 |
| 周07.pdf | 2–3 | OpenCL、OpenACC、OpenMP、MPI 等主题 |
| 周07.pdf | 148–154 | PMPP 参考书与课程总结目录 |
| 周08.pdf | 2–4 | Triton、TileLang、cuTile 及参考资料 |
| 9-10周.pdf | 2 | One/Two/Three-Loop、SIMT Stack、Warp Scheduling、Scoreboard、Operand Collector、Instruction Replay |
| 11周2.pdf | 2 | Branch Divergence、Warp Compaction、Scalarization、Register File Architecture |\n| 13、14周.pdf | 2–99 | First-Level Memory Structures、Scratchpad/L1、Texture Cache、On-Chip Interconnection Network、Memory Partition、L2 Cache |

## 三、尚未取得的课程材料

- CUDA 编程第 5 课（课程周次 6）。
- 第 11–12 周国产 GPU/CANN 课程讲义。
- 第 13–14 周 NVIDIA 大模型 GPU 编程原版讲义。
- 第 15 周总复习课件或复习提纲。
- 教师单独发布的习题集、作业题和标准答案。
- 历年期末试卷、评分细则（若有）。

当前文件中没有可确认的独立教师标准答案。不要把模型生成的答案标记成教师答案。

## 四、原始 PDF 入库说明

原始 PDF 当前以用户 Project 上传件及本地离线包为准；本次没有将教师 PDF 二进制提交到 GitHub。离线包内的 `source_pdfs/` 保留原始文件名，`bionic_import/` 保留逐页文本，`index/` 保存 1,308 条页面记录、SQLite 搜索索引和 SHA256 manifest。分享权限未确认前，不把教师讲义上传到仓库。

本地包构建报告：[2026-12-09 local corpus build](../coordination/outbox/20261209-gpu-exam-local-corpus-build.md)。

## 四-A、本地离线语料包 v0.1.0（2026-12-09）\n\n- 纳入 9 份 GPU 课程 PDF，共 1,308 页；逐页文本与 PDF 原件 SHA256 已核验。\n- 搜索数据库：SQLite FTS5 trigram；附 Python 标准库搜索工具和 JSONL fallback。\n- Bionic 导入候选：每份 PDF 对应一个带 PDF 物理页码标记的 TXT；尚未在用户本机验证导入与页码保留。\n- 文本提取不包含所有图像、公式截图和版面；搜索后须回看原始 PDF。\n- 不含题库评测题、answer_key_private 或 evaluation 文件。\n- `13、14周.pdf` 的封面/正文是 GPU 架构简介（四）与一级存储结构，不是大模型 GPU 编程原版讲义。\n\n## 五、题库来源标记

每道题至少标记以下来源类型之一：

- TEACHER：教师讲义、习题或试卷中的原题。
- STUDENT_PROJECT：往届学生公开项目/题库；未证实是教师原题。
- TEXTBOOK：教材习题或基于教材内容改编。
- OFFICIAL：根据厂商官方文档编写。
- RESEARCH：根据论文或研究资料编写。
- GENERATED：本项目为覆盖大纲而自拟的练习题。第三方 AI 生成数据必须另记生成者和原始文件，不得标成 TEACHER。

教师原题与自拟题不得混在一起统计。教师答案、独立参考答案和模型作答分开保存。

## 五、教师 Gitee 项目（外部代码/文档资料）

| 仓库 | 主要内容 | 建议纳入 | 不建议默认纳入 |
|---|---|---|---|
| https://gitee.com/gpuap/nutshellgpu | 自研教学 GPU 架构、C++ 功能/周期模拟器、SystemVerilog RTL、Python 工具链、00–10 架构规格书 | README、CHANGELOG、架构规格书、SAXPY/矩阵乘/LeNet 示例、关键 RTL 和工具链接口 | build 产物、缓存、与大纲无关的所有测试数据 |
| https://gitee.com/gpuap/NutShellGPUbackend | OpenROAD RTL→GDS 流程、课程指导文档、flow 脚本、EDA 工具源码/参考树、Sky130 | GuidanceHW2Basic、Proposal、实验指南、OpenROAD 方法学、GPU 加速手册、关键 flow 和 NSM 相关 RTL | OpenROAD/Yosys/Magic/Netgen/ORFS 全量源码、Sky130 PDK 大型二进制、重复网表/GDS/日志 |

详细用途、版本、依赖和去重规则见 [REPOSITORY_REGISTER.md](REPOSITORY_REGISTER.md)。

## 六、资料更新与离线索引

- 后续可继续加入新的讲义、习题、教材摘录、论文、网页导出和代码仓库。
- 每个外部仓库记录 URL、分支、commit SHA、访问日期和文件 SHA256。
- 上游更新先比较版本差异，再更新知识笔记与索引；保留旧版来源记录。
- 原始资料和人工知识笔记可持续修改；RAG 向量索引可增量更新或重建。
- 新增资料不要求重新训练基础 LLM。模型更新策略见 [MODEL_UPDATE_POLICY.md](MODEL_UPDATE_POLICY.md)。
- 课程答案继续与模型语料分离。

## 七、教师 Gitee 项目文档与批注

- NutShellGPU：[README](https://gitee.com/gpuap/nutshellgpu/blob/master/README.md)、[GuidanceHW1Basic.md](https://gitee.com/gpuap/nutshellgpu/blob/master/GuidanceHW1Basic.md)、架构规格 00–10。
- NutShellGPUbackend：[README](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/README.md)、[GuidanceHW2Basic.md](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/GuidanceHW2Basic.md)、[实验指南.md](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/实验指南.md)、[OpenROAD模块加速方法学.md](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/OpenROAD模块加速方法学.md)。
- 直接考试提示：HW2 指引 §4.1 明确提到期末 4-lane 手算题。
- 文档首轮摘录和考试相关性分级见 [TEACHER_NOTES_EXAM_MAP.md](TEACHER_NOTES_EXAM_MAP.md)。
- 尚未逐项审阅源码注释、全部提交差异和公开 PR/Issue 评论；状态见 [PROGRESS.md](PROGRESS.md)。
- GPU加速实施手册.md 的文档头标记为教师/助教内部资料，暂不导入学生考试语料。

### 关键 RTL 教学注释来源（已完成首轮）

- NutShellGPU_hw/rtl/simt_stack.sv：IPDOM、SSY、分歧路径重排、pre-Volta SIMT deadlock。
- NutShellGPU_hw/rtl/scoreboard.sv：RAW/WAW/WAR、depvec、4 项/warp 设计理由。
- NutShellGPU_hw/rtl/operand_collector.sv：RF 4-bank、collector、bank conflict delay 与 LSU replay 的区别。
- NutShellGPU_hw/rtl/nsm.sv：顶层教学 RTL 的简化边界。
- NutShellGPU_hw/rtl/l1d.sv：accept/replay/miss、非停滞接口、L1D 一致性限制。
- NutShellGPU_hw/rtl/dram_ctrl.sv：FR-FCFS 与 DRAM bank/row 调度。
- NutShellGPUbackend/NutShellGPU/PROGRAMMING_GUIDE.md：教材章节/页码交叉引用与 exec_mask 说明。

详细教学摘录见 [TEACHER_NOTES_EXAM_MAP.md](TEACHER_NOTES_EXAM_MAP.md) §8–10。上述教材页码不是课堂 PPT 页码，后续仍需逐页对应。

### SIMT 相关课堂 PDF 页码

- 03周.pdf pp.36–48：SIMT 核前端与 Per-Warp Reconvergence Stack；pp.46–47 介绍 PC/RPC/Active Mask 和 T1–T4 示例。
- 9-10周.pdf pp.20–25：SIMT Execution Mask、嵌套 CUDA C/PTX、SIMT Stack operation、reconvergence point 与 IPDOM。
- 周05.pdf pp.4–10：Warp as Scheduling Units、Warp 内 SIMD、Control Divergence 定义和例子。
- 11周2.pdf p.26：per-warp SIMT Stack 在分支收敛时的作用，作为研究方向背景。
- 4-lane 手算题的直接教师提示仍来自 NutShellGPUbackend GuidanceHW2Basic.md §4.1；Gitee 03 册 §4.7 给出 A/B/F/C/D/E/G mask 路径。课堂 PPT 的其他示例不可误标为该考试原题。

### Memory Coalescing / Shared Bank Conflict 页码与教师来源

- 周05.pdf PDF pp.32–40：Burst Section、Coalesced/Un-coalesced Loads、Lane 索引、二维数组布局、矩阵乘法访问和输入 Tile。
- 03周.pdf PDF pp.96–98：Shared Memory Bank；pp.53–55：Register File Bank / Operand Collector。
- NutShellGPU 04 册 §2：Shared Bank mapping/conflict/broadcast/replay；§3：32B sector / 128B line coalescing。
- NutShellGPU HW1 Guidance §4.4/§4.7：NCHW/OIHW 卷积参考映射与 coalescing/tiling 调优提示。
- 对应知识笔记：knowledge/memory_coalescing.md v0.2；knowledge/shared_memory_bank_conflict.md v0.1。
- 两处需要澄清的源内差异见 TEACHER_NOTES_EXAM_MAP.md §14。

### Warp Scheduling / Scoreboard / Operand Collector / Replay

- 03周.pdf pp.39–44：SIMT 核取址/译码/I-Buffer/发射；Round-Robin Priority。
- 03周.pdf pp.49–50：Scoreboard、RAW/WAR/WAW。
- 03周.pdf pp.53–55：Operand Collector、RF Bank 仲裁。
- 9-10周.pdf pp.66–75：Warp Scheduling 与延迟隐藏。
- 9-10周.pdf pp.91–104：Two-Loop Scoreboard；pp.106–117、141–145、163：Three-Loop/Operand Collector；pp.182–190：Instruction Replay。
- NutShellGPU 03 册 §§5–8、scoreboard.sv、operand_collector.sv、nsm.sv。
- 对应笔记：knowledge/warp_scheduler_scoreboard_operand_collector.md v0.1。
- 课件 4 Collector Units 与 Gitee 8 Collector Units 差异见 TEACHER_NOTES_EXAM_MAP.md §15。

### GPU 总体架构 / NoC / L2 / DRAM 页码与教师规格

- 02周-2026秋.pdf pp.5–6：第 3–6 周 GPU 架构范围，包含总体架构、SIMT 核、NoC、L2、访存系统。
- 03周.pdf pp.8–9：GPU 总体架构与 GPGPU-Sim 结构图；pp.34–37：SIMT Core、Cache、NoC；pp.94–100：存储类型；pp.102–103：CTA 调度。
- 周05.pdf pp.24–30：DRAM Core Array、Burst、Banking、GPU off-chip memory subsystem。
- NutShellGPU 00 册 §§2–4：系统级拓扑、GPC/NSM、NoC、Memory Partition。
- NutShellGPU 04 册 §§7–9、11–12：地址映射、NoC、L2 slice、FR-FCFS、GDDR5 Bank/Row 时序。
- 对应知识笔记：knowledge/gpu_overview_noc_l2_dram.md v0.1。
- 当前课堂 PPT 只对 NoC/L2 给出高层结构示意；flit/VC、L2 参数、MP hash 和 FR-FCFS 来自教师 Gitee 规格，已明确区分。

### CUDA 索引 / 同步 / Tile / Stencil 页码与教师规格

- 04周.pdf pp.24–28：Host/Device、Grid/Block/Thread、1D 索引、Block 内协作。
- 04周.pdf pp.48–52：多维 Grid、Row-major、PictureKernel、16×16 launch。
- 04周.pdf pp.82–86：CUDA Memory Spaces、变量 scope/lifetime、Shared Memory。
- 04周.pdf p.107：__syncthreads() 的 Block barrier 规则。
- 04周.pdf pp.114–116、120–133：Tiled Matrix Multiplication、任意尺寸、边界处理。
- 周05.pdf pp.4–6：多维 Block 线性化和 Warp 分组。
- 周05.pdf pp.44–64：1D/2D Convolution、Ghost Elements、Tiled Convolution。
- 周05.pdf pp.68–73：Pitch、图像矩阵、Constant Mask。
- 周05.pdf pp.79–88：Stencil Tiling 数据复用估算。
- NutShellGPU 01 册 §§1–3、7：线程线性化、通信同步、BAR.SYNC、MEMBAR、Atomic。
- 对应知识笔记：knowledge/cuda_indexing_sync_tiled_patterns.md v0.1。
- 04周.pdf p.131 的文本提取显示关闭输出有效性 if 的右花括号先于 __syncthreads()，屏障位于输出条件之外；与 p.107 和 01 册全 CTA barrier 规则一致。


### 周07.pdf：并行编程模型与 Multi-GPU 页码

- pp.4–14：OpenCL Data Parallel Model（NDRange、Work-group、Work-item、SPMD、同步范围）。
- pp.15–20：OpenCL Device Architecture、Global/Constant/Local/Private Memory、Context。
- pp.21–33：OpenCL Host API、Command Queue、Buffer、Program/Kernel Build、Host↔Device Transfer、NDRange launch。
- pp.35–57：OpenACC pragma、copyin/copyout、Parallel/Loop、Gang/Worker、Kernels Construct。
- pp.60–70：OpenMP shared-memory threading、parallel/parallel for、变量作用域、barrier/critical/single。
- pp.72–88：Multi-GPU CUDA Host APIs、cudaSetDevice、Unified Memory、Peer Access、cudaMemcpyPeerAsync。
- pp.89–100：Batch/Cooperative Multi-GPU patterns、OpenMP Host Threads + CUDA Streams、Cooperative Groups Multi-Device Launch。
- pp.103–117：MPI Process/Rank/Communicator、MPI_Send/Recv/Barrier、Vector Addition。
- pp.119–130、132–146：3D Stencil Domain Decomposition、Halo/Ghost Exchange、MPI_Sendrecv、MPI+CUDA、CUDA Streams 与 Host staging。
- p.147：MPI Collective Communication（Barrier、Broadcast、Reduce、Gather、Scatter）。
- 对应知识笔记：knowledge/parallel_programming_models_opencl_openacc_openmp_mpi.md v0.1。
- 注意：Multi-GPU 章节的 OpenMP 是主机线程调度多个 CUDA GPU，不是 OpenMP target offload；MPI+CUDA 详细示例显式使用 Host Buffers。


### 周08.pdf：Tile 编程与大模型 GPU 编程内容（已复核）

- pp.1–5：课程第七课《大模型的GPU编程》目录与 Triton Tutorials 总览。
- pp.12–21：Fused Softmax；课程强调单次读取/融合、2 的幂 Block、Padding 与 Mask。
- pp.23–33：Triton Matrix Multiplication、M/N/K Block、Program Instance、Grouped Ordering 与 L2 locality。
- pp.35–42：Low-Memory Dropout、Layer Normalization。
- pp.44–51：Fused Attention，引用 FlashAttention / FlashAttention-2。
- pp.58–68：Group GEMM、Persistent Matmul、TMA-based example；p.62 的 CC≥9.0 是该示例限制。
- pp.70–100：Triton Language API、MLIR Dialects、TMA/Barrier/WGMMA 等操作与 Debugging。
- pp.104–106：TileLang 入口/简介；教师讲义展开有限。
- pp.107–116：cuTile Python、Tile/Array、`@ct.kernel`、`ct.launch()`、`ct.load/store()`、Tile IR。
- 对应知识笔记：knowledge/triton_tilelang_cutile.md v0.1；knowledge/llm_gpu_programming_flashattention.md v0.1。

### 缺失周次的官方补充（明确不是教师讲义）

- CANN（第11–12周）：华为 Ascend C 官方算子开发指南，Host Tiling / Device Kernel、Tiling 结构体、CopyIn/Compute/CopyOut；对应 knowledge/cann_ascend_c.md v0.1。
- 大模型（第13–14周）：FlashAttention NeurIPS 2022 论文，IO-aware tiling、online softmax、减少 HBM traffic；对应 knowledge/llm_gpu_programming_flashattention.md v0.1。
- 取得教师原版讲义后，应以教师讲授范围校准外部补充笔记，不把补充内容伪装成课堂原文。

## 八、公开往届学生题库检索

- 首轮公开检索未找到可核验的完整历年期末原卷或教师标准答案；不代表校内/私人资料不存在。
- 教师直接考试提示仍为 NutShellGPUbackend / GuidanceHW2Basic.md §4.1 的 4-Lane SIMT 手算题，详见 TEACHER_NOTES_EXAM_MAP.md。
- 找到 2025 秋季国科大同课程学生项目 GPU-Tutor：https://github.com/Juneh01/GPU-Tutor。项目含 8,140 条处理后 Q&A 记录、基础/拓展问答评测文件和明确标注 Doubao 生成的 695 条数据；全部属于 STUDENT_PROJECT / 生成数据候选，不能冒充教师原题。
- GPU-Tutor 的 docs 目录主要为 2025 大作业二评测系统、作业 PDF 和项目展示 PPT，不是期末卷。
- 详细数据计数、文件 SHA、脚本评测方式和导入建议见 [PUBLIC_EXAM_RESOURCE_REVIEW.md](PUBLIC_EXAM_RESOURCE_REVIEW.md)。