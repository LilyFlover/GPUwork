# 教材、官方文档与研究资料登记

检索日期：2026-12-05。优先使用教材出版社、标准组织、芯片厂商官方文档和同行评审论文。外部资料是课程讲义的补充，不自动等同于考试要求。

## 一、核心教材

### 1. General-Purpose Graphics Processor Architectures

- 作者：Tor M. Aamodt、Wilson Wai Lun Fung、Timothy G. Rogers。
- 出版社：Springer Cham，2018。
- DOI / 页面：https://link.springer.com/book/10.1007/978-3-031-01759-9
- 内容结构：Introduction、Programming Model、The SIMT Core: Instruction and Register Data Flow、Memory System、Crosscutting Research on GPU Computing Architectures。
- 对应课程：GPU 总体架构、SIMT 核、调度/记分板/操作数收集器、存储系统和架构研究方向。
- 优先级：架构部分的首要补充教材。课堂讲义第 8–11 课多处直接引用本书。

### 2. Programming Massively Parallel Processors: A Hands-on Approach

- 课堂讲义引用：David B. Kirk、Wen-mei W. Hwu，第三版，2016/2017，ISBN 978-0-12-811986-0。
- 出版社页面：https://www.sciencedirect.com/science/book/9780128119860
- 第三版相关章节：CUDA 程序结构、线程组织、同步、资源分配、线程调度、存储与数据局部性、带宽、Warp/SIMD、卷积/Stencil、Prefix Sum、Histogram、MPI、OpenACC、OpenCL。
- 更新版补充：Wen-mei W. Hwu、David B. Kirk、Izzat El Hajj，第四版，2022，ISBN 978-0-323-91231-0。
- 第四版页面：https://www.sciencedirect.com/book/9780323912310/programming-massively-parallel-processors
- 使用建议：以课堂引用的第三版对齐教师讲授口径；第四版用于补充较新的并行模式和案例。不要因为新版内容更多就把它全部列入考试范围。

## 二、NVIDIA 官方资料

### 3. CUDA C++ Programming Guide

- 官方入口：https://docs.nvidia.com/cuda/cuda-programming-guide/
- 重点：异构编程模型、GPU 硬件抽象、SIMT Kernel、内存模型、同步、Tile Kernel。
- 用途：核对 CUDA 编程语义和当前 API/硬件抽象。

### 4. CUDA C++ Best Practices Guide

- 官方入口：https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/
- 重点：Host–Device 数据传输、存储空间、内存合并访问、数据局部性、共享内存、并行效率和性能分析。
- 用途：访存合并、内存带宽和优化原则的权威补充。

### 5. NVIDIA Accelerated Computing Teaching Kit

- 官方入口：https://developer.nvidia.com/teaching-kits
- 相关内容：CUDA C、Memory and Data Locality、Thread Execution Efficiency、Memory Access Performance、Parallel Computation Patterns、Host–Device Transfer、OpenACC、MPI、OpenCL。
- 用途：与课程 CUDA 编程部分高度相关，可作为讲义之外的结构化学习资料。

### 6. GPGPU-Sim

- 官方入口：https://gpgpu-sim.org/
- 用途：帮助理解 GPU 微架构模拟、SIMT 执行和体系结构研究。
- 注意：模拟器模型有明确的架构代际和建模假设，不能把模拟结果直接当作当前 NVIDIA GPU 的实测行为。

## 三、Tile / DSL 编程资料

### 7. Triton 官方教程

- 官方教程：https://triton-lang.org/main/getting-started/tutorials/
- 涵盖：Vector Addition、Fused Softmax、Matrix Multiplication、Low-Memory Dropout、Layer Normalization、Fused Attention、Group GEMM、Persistent Matmul。
- 用途：与周08.pdf 的课程示例直接对应。

### 8. TileLang

- 官方文档：https://tilelang.com/index.html
- GitHub：https://github.com/tile-ai/tilelang
- 用途：学习 Tile 编程抽象、编译流程、GEMM/Attention 算子和多后端概念。
- 注意：项目仍在快速演进；安装和 API 说明必须记录版本，不要将最新后端能力误认为课程讲义中的固定要求。

### 9. NVIDIA cuTile / CUDA Tile

- cuTile Python 文档：https://docs.nvidia.com/cuda/cutile-python/index.html
- Quickstart：https://docs.nvidia.com/cuda/cutile-python/quickstart.html
- CUDA Tile 介绍：https://developer.nvidia.com/cuda/tile
- 用途：理解从 SIMT Thread 编程转向 Tile 编程的抽象变化，以及 Tensor Core/TMA 等硬件特性如何被更高层接口利用。
- 版本注意：cuTile Python、CUDA Tile C++ 和 CUDA Toolkit 的依赖版本不同；C++ 接口与 Python 接口的可用性不能混为一谈。考试复习以概念和讲义示例为主，不要求在无 NVIDIA GPU 的笔记本上运行。

## 四、国产 GPU / CANN 资料

### 10. 华为昇腾 CANN 文档中心

- 官方入口：https://www.hiascend.com/cann/document
- Ascend C 编程指南入口：https://www.hiascend.com/zh/ascend-c
- 用途：补充 CANN 软件栈、Ascend C 编程模型、Kernel/Host API、硬件架构、编译运行、调试和性能调优。
- 版本注意：文档中心同时包含正式版和 Beta 版。知识库应记录具体版本；课程讲义未取得前，不推断教师要求掌握某个特定版本的全部 API。

## 五、并行标准与大模型算子研究

### 11. Khronos OpenCL Registry

- 官方入口：https://registry.khronos.org/OpenCL/
- 用途：核对 OpenCL API、OpenCL C 和设备执行模型。课程复习以基本概念和 CUDA 对照为主。

### 12. FlashAttention

- 论文：Tri Dao、Daniel Y. Fu、Stefano Ermon、Atri Rudra、Christopher Ré，FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness，NeurIPS 2022。
- 论文页面：https://proceedings.neurips.cc/paper/2022/hash/67d57c32e20fd0a7a302cb81d36e40d5-Abstract.html
- arXiv：https://arxiv.org/abs/2205.14135
- 用途：作为 LLM GPU 算子、Attention、Tiling、片上 SRAM 与 HBM 数据搬运优化的代表性案例。
- 注意：论文报告的性能结果与具体硬件、形状和实现相关，不可直接套用成固定加速比。

## 六、资料使用顺序

1. 先读课程大纲和课堂讲义，建立教师讲授范围。
2. 架构部分优先查 Aamodt 等人的 GPU 架构教材。
3. CUDA 部分以课堂引用的 PMPP 第三版为基准，用 CUDA Programming Guide 和 Best Practices Guide 校正。
4. Tile 部分按 Triton → TileLang → cuTile 的课程顺序整理。
5. CANN 部分使用昇腾官方 Ascend C 文档补缺。
6. 大模型部分先覆盖 GEMM、Softmax、Attention、Fusion 和 IO-aware Tiling，再根据教师原版讲义收缩范围。

## 七、来源质量与版本控制

- P0：教师大纲、课堂讲义、教师习题、考试通知。
- P1：教材、标准组织规范、NVIDIA/Huawei 官方文档。
- P2：同行评审论文、官方模拟器和开源项目文档。
- P3：博客、论坛和非官方教程，仅用于解释直觉，不单独支撑关键结论。

每个知识条目记录来源 URL、作者/机构、版本或发布日期、访问日期、章节/页码和适用硬件范围。若不同来源冲突，先说明差异，再区分课堂简化模型、编程模型语义和具体硬件实现。

### 特别提醒：访存合并的两个描述层次

周05.pdf 第 32–34 页用 DRAM burst section 解释合并与非合并访问；现代 CUDA 文档则以 memory segment/transaction 描述 warp 的全局内存访问。前者适合建立直观模型，后者用于核对现代硬件的事务行为。题目若明确给出 burst size、segment size 或 warp size，应按题目条件计算，不能无条件套用某个固定事务宽度。

## 八、版权与归档

- 不将整本商业教材或未经许可的教师讲义全文复制到知识库。
- 优先保存自写摘要、短摘录、页码索引和原始 URL。
- 原始课程 PDF 若要放入 GitHub，先确认仓库可见性和教师材料的分享权限；本轮尚未提交 PDF 二进制文件。

## 八、教师 Gitee 教学项目

### 13. NutShellGPU

- 仓库：https://gitee.com/gpuap/nutshellgpu
- 当前读取分支：master；访问日期：2026-12-05；README 标注版本 1.4。
- 定位：自研 NTAS1 指令集的教学 GPU 硬件仿真器与模拟器。
- 组成：SystemVerilog RTL、C++ FuncSim/CycleSim、Python 工具链（NTCC/NTASM/NTDB/ntrun/ntruntime）、架构规格书和教学示例。
- 推荐用于：GPU 编程模型、SIMT 栈、Scoreboard、流水线、寄存器/存储系统、指令执行和周期级性能分析。
- 优先阅读 00–10 架构规格书及 SAXPY/矩阵乘/LeNet 示例。
- 环境：主工具链 Python 3.10+、C++17 编译器；CMake 3.16+ 可选；NumPy 用于 LeNet 示例。普通 FuncSim/CycleSim 不需要 NVIDIA GPU；CUDA 对照路径才需要 NVIDIA GPU 与 NVRTC。
- 注意：NutCC 是实验性独立路线，需要 LLVM Clang 18.1.x 等额外依赖；本阶段不安装。

### 14. NutShellGPUbackend

- 仓库：https://gitee.com/gpuap/NutShellGPUbackend
- 当前读取分支：main；访问日期：2026-12-05；README 标注流程版本 1.0。
- 定位：基于 NutShellGPU RTL 的 OpenROAD RTL→GDSII 物理设计流程。
- 推荐用于：RTL 实现、综合、布局布线、时序、DRC/LVS、Profiling 和物理版图案例。
- 优先阅读：GuidanceHW2Basic.md、Proposal.md、实验指南.md、GPU加速实施手册.md、OpenROAD模块加速方法学.md、flow/ 中的关键脚本，以及 NSM/Scoreboard/SIMT Stack 相关 RTL。
- 环境：以 Docker 和项目 OpenLane 镜像为主要运行方式；仓库 README 说明镜像准备完成后可在离线环境运行。
- 用户此前已为课程 HW2 配置 WSL2、Docker Desktop、OpenLane 2024.09.22 和相关 EDA 工具并完成基础流程；当前不建议重复安装或重跑。

### 两个项目的使用边界

- NutShellGPU 是主教学架构/模拟器来源；NutShellGPUbackend 内含一份 NutShellGPU 设计副本。
- 架构规格以主仓库为主；RTL→GDS 流程以 backend 仓库为主。
- 不要将 backend 内嵌副本与主仓库重复灌入检索索引。
- 不建议把 OpenROAD/Yosys/Magic/Netgen/ORFS 全量源码和 Sky130 PDK 全量资产纳入考试知识库；优先索引教师文档、规格书、少量关键 RTL 和 flow 脚本。
- 资料导入时记录 branch、commit、文件相对路径和 SHA256。具体目录与安装矩阵见 [REPOSITORY_REGISTER.md](REPOSITORY_REGISTER.md)。

## 九、教师 Gitee 文档中的考试提示

- NutShellGPUbackend / GuidanceHW2Basic.md §4.1 明确将 4-lane SIMT 宽度与期末 4-lane 手算题联系起来。
- NutShellGPU / NutShellGPU_spec/03_NSM_SIMT核心微结构.md §4.7 的 4-lane 嵌套分支/SIMT Stack 例子是对应的高价值学习来源。
- NutShellGPU / 01 编程模型与 ABI、03 SIMT 核、04 存储系统规格分别补充线程层次/同步、Warp 调度与 Scoreboard、Coalescing 与 Shared Bank Conflict。
- 教师批注、考试相关性分级和教学模型数值的适用边界见 [TEACHER_NOTES_EXAM_MAP.md](TEACHER_NOTES_EXAM_MAP.md)。

## 十、本地模型与离线运行资料（2026-12-05）

### 15. Qwen3.5-4B（首测候选）

- LM Studio 模型页：https://lmstudio.ai/models/qwen/qwen3.5-4b
- GGUF 仓库：https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF
- Q4_K_M 文件大小：约 2.71 GB（模型权重文件；运行时、上下文 KV Cache 和文档索引另占内存）。
- 架构：Qwen3.5，4B 参数；LM Studio 页面列有 Reasoning / Vision Input 能力。
- 本项目首测只需要文本输入，不下载额外视觉投影文件；若未来要让模型直接看扫描图，再单独评估图像编码器。
- 状态：在线目录确认存在；尚未在用户 Windows 笔记本下载或运行。

### 16. Qwen3-4B-Instruct-2507（文本对照候选）

- LM Studio 模型页：https://lmstudio.ai/models/qwen/qwen3-4b-2507
- GGUF 仓库入口：https://huggingface.co/lmstudio-community/Qwen3-4B-Instruct-2507-GGUF
- Q4_K_M 文件约 2.5 GB。
- 该 2507 Instruct 变体是非思考模式，模型卡强调指令跟随、逻辑推理、文本理解、数学、科学和代码能力；作为纯文本对照模型。
- 状态：在线目录确认存在；尚未在用户 Windows 笔记本下载或运行。

### 17. LM Studio 离线运行与文档问答

- Offline Operation：https://lmstudio.ai/docs/app/offline
- Chat with Documents / RAG：https://lmstudio.ai/docs/app/basics/rag
- LM Studio 官方说明：下载到本机的模型可离线聊天；本地文档问答/RAG 和 localhost API 可离线工作。模型搜索、下载、Runtime 下载/更新需要网络。
- 运行时与模型都必须在断网前下载；文档索引和 Embedding 若使用本地组件，也要在断网前验证已准备完成。
- 内置 RAG 是否能稳定返回精确 PDF 页码尚待本机测试；不能默认认为引用页码准确。

## 十一、往届学生项目与公开问答题库（2026-12-05）

### 18. GPU-Tutor（2025 秋季国科大同课程学生项目）

- 仓库：https://github.com/Juneh01/GPU-Tutor
- 定位：2025 秋季国科大《GPU架构与编程》学生项目，采用 Qwen3-0.6B + SFT/DPO + 多索引 RAG。
- README 报告 rag_qna 约 8,000 chunks；`data/processed_dataset_converted.json` 有 8,140 条 Q&A 记录。
- 评测候选：`data/test_dataset_base.json` 105 条、`data/test_dataset_bonus.json` 191 条；另有 `test_ground_truth_base.json` 100 条、`test_ground_truth_bonus.json` 95 条。它们是项目自建评测集，不是教师原题；两组同名 base/bonus 文件的题干集合互不重合。
- 生成数据：`data/doubao_generated.json` 695 条；13 个 `data/qna/doubao_bonus_*.json` 文件合计 695 条，与前者逐条完全相同，不可重复计数。
- `docs/` 中主要是 2025 课程大作业二评测系统、作业 PDF 和项目展示 PPT，不是期末试卷。
- 用途：可作为 `STUDENT_PROJECT` 候选题库/问答语料；按当前 2026 秋季大纲过滤并人工核验后再导入。不要将其标为 TEACHER，不建议首轮全量导入 8,140 条。
- 许可证注意：仓库 README 标注 Apache-2.0；数据中可能包含第三方文档衍生内容，代码许可证不自动解决所有数据再分发权问题。首轮仅登记链接与文件身份。

### 19. 其他往届课程实践仓库

- 2024 CUDA 大作业一：https://github.com/Soappyooo/pointnet_cuda_eval。
- 2024 Triton 大作业二：https://github.com/Soappyooo/pointnet_triton_train。
- 两者均是课程项目实现/优化经验，不是期末试卷。可作为实践背景补充，不纳入真题统计。

### 来源标签扩展

- 新增 `STUDENT_PROJECT`：往届学生公开项目、学生整理的题库或问答数据。没有教师原题证据时，即使仓库名称含课程名，也不得标为 `TEACHER`。
- `GENERATED` 仍只用于我们自己编写的练习题；明确标注由第三方模型生成的数据应在来源说明中写明生成者/文件名，不能冒充教师题。

详细检索判断、样本计数、Git blob SHA 和未纳入来源见 [PUBLIC_EXAM_RESOURCE_REVIEW.md](PUBLIC_EXAM_RESOURCE_REVIEW.md)。
