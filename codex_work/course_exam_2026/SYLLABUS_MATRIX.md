# 课程大纲与知识点映射

来源：02周-2026秋.pdf，第 5–6 页（课程内容），第 18–19 页（期末考试信息）。以下按大纲组织，不按已上传文件的先后顺序组织。

## 一、周次范围

| 周次 | 大纲内容 | 目前对应材料 | 状态 |
|---|---|---|---|
| 2 | GPU 简介、课程简介、AI Coding、课程大作业 | 02周-2026秋.pdf；另有 01-背景介绍.pdf（主题不匹配） | 已有课程介绍 |
| 3–6 | GPU 架构：总体架构、SIMT 核、NoC、L2、访存系统等 | 03周.pdf；9-10周.pdf；11周2.pdf | 部分覆盖；需补缺失课次 |
| 7–9 | CUDA 编程（NVIDIA 原版教案） | 04周.pdf、周05.pdf、周07.pdf | 部分覆盖；缺第 5 课 |
| 10 | Tile 编程：Triton、TileLang、cuTile | 周08.pdf | 已有入门和部分教程 |
| 11–12 | 国产 GPU 编程，含华为 CANN | 暂无对应课程讲义；大纲 PDF 提到 Ascend C 参考资料 | 缺失 |
| 13–14 | 大模型（NVIDIA 原版教案） | 周08.pdf 有一部分 Triton/Tile 编程内容 | 部分覆盖；教师原版大模型讲义缺失 |
| 15 | 大作业讲解、颁奖、总复习 | 暂无 | 缺失 |
| 16 | 期末考试 | 大纲已提供 | 已知考试形式，具体题型未确认 |

课程 PDF 记录期末考试为第 16 周、线下纸质试卷、开卷；期末考试占总评 30%。用户另行转述的“本地 AI 允许、考试不能联网”作为教师口头补充要求记录，不能与 PDF 原文混写。

## 二、按知识域拆分的复习地图

### A. GPU 概览与总体架构

- GPU 的发展历史、图形处理到 GPGPU 的演进。
- CPU 与 GPU 的设计目标差异；吞吐量与延迟的权衡。
- GPU 总体结构：GPC/计算簇、SM/SIMT 核、互联网络、缓存和显存系统。
- 编程模型与硬件模型之间的关系。
- GPGPU-Sim 等架构模拟器的用途和边界。

主要材料：03周.pdf；参考书《General-Purpose Graphics Processor Architectures》。

### B. SIMT 核与指令执行微架构

- Thread、Warp、Block 与 SIMT 执行关系。
- SIMT 前端、取指、译码、执行掩码和 SIMT Stack。
- Warp Scheduling、指令缓冲、Scoreboard。
- Operand Collector、结构冲突与 Instruction Replay。
- One-Loop、Two-Loop、Three-Loop Approximation。
- 延迟隐藏、多 Warp 驻留和寄存器文件资源约束。

主要材料：03周.pdf；9-10周.pdf。

### C. 分支分歧与微架构研究方向

- Warp 内控制流分歧的成因与执行影响。
- Warp Compaction、Intra-Warp Divergent Path Management。
- 有限 MIMD 能力与复杂分支管理。
- Scalarization、Uniform/Affine Variables。
- Hierarchical、Drowsy、Virtualized、Partitioned Register File 与 RegLess。

主要材料：11周2.pdf。注意区分“传统机制解释”和“研究方向提案”，不能把论文中的候选机制当成现有 GPU 的普遍实现。

### D. GPU 存储系统与访存性能

- DRAM 阵列、Bank、Burst、带宽与延迟。
- Global、Shared、Local、Constant、Register 等 CUDA 存储空间。
- L1/L2 Cache、数据局部性、数据复用。
- Memory Coalescing、访存事务和地址布局。
- Host–Device 数据传输、Unified Memory。
- 访存延迟隐藏与并发执行。

重点材料：周05.pdf 第 22–40 页；04周.pdf 的 CUDA Memories 部分；03周.pdf 的存储系统部分。

**特别核对项：**周05.pdf 第 32–34 页使用 DRAM burst-section 的教学抽象解释合并访问；现代 CUDA 编程指南用 32-byte memory segments 等术语解释全局内存访问事务。复习时要同时保留“课堂模型”和“现代硬件文档模型”，不能将某一代硬件的事务粒度当成所有 GPU 的固定常数。

### E. CUDA 编程模型与基本编程

- Host/Device 异构执行模型。
- Kernel、Grid、Block、Thread 和索引计算。
- Kernel Launch、数据分配与 H2D/D2H 传输。
- CUDA C 程序结构、SPMD 编程。
- 设备属性、线程调度和资源分配。

主要材料：04周.pdf；参考书 PMPP 第 3 版第 2–3 章及第 4 版相应章节。

### F. CUDA 内存、同步与并行算法模式

- CUDA 各类存储空间的作用和可见范围。
- Shared Memory、Tiling、数据复用。
- Block 内同步与 __syncthreads() 的正确使用条件。
- Tiled Matrix Multiplication、边界处理和任意矩阵尺寸。
- Warp/SIMD 执行效率、Control Divergence。
- Stencil、Reduction 等并行计算模式。
- 计算与通信重叠。

主要材料：04周.pdf、周05.pdf、周07.pdf。CUDA 编程第 5 课缺失，相关内容需补齐后再确定讲授边界。

### G. 其他并行编程模型

- OpenCL：Platform/Device/Context/Queue/Kernel/NDRange/Work-item/Work-group。
- OpenACC：Directive/Pragma 与编译器管理的并行化。
- OpenMP 与 Multi-GPU 编程。
- MPI：点对点通信、集合通信、Halo Exchange，以及与 CUDA 的协作。

主要材料：周07.pdf。

### H. Tile 与领域专用 GPU 编程语言

- Triton 编程模型、Program/Tile、Mask、Layout 和 Kernel Launch。
- Vector Add、Fused Softmax、Matrix Multiplication。
- Dropout、Layer Normalization、Fused Attention。
- Group GEMM、Persistent Matmul。
- TileLang 的编程抽象、编译流程和后端。
- cuTile/CUDA Tile 的 Tile Kernel 编程模型及硬件特性。

主要材料：周08.pdf。具体 API 和版本需以对应官方文档为准。对应笔记：[triton_tilelang_cutile.md](knowledge/triton_tilelang_cutile.md)。

### I. 国产 GPU/NPU 与 CANN

- CANN 软件栈及其在 Ascend 软硬件之间的作用。
- Ascend C 编程模型、Kernel、Host/Device 侧职责。
- AI Core 计算与存储单元的基本抽象。
- Tiling、数据搬运、同步、编译运行、调试和性能调优。
- 与 CUDA/SIMT/Tile 编程的异同。

课程讲义尚未取得；先以昇腾官方文档补充，取得教师讲义后再校准考试范围。对应笔记：[cann_ascend_c.md](knowledge/cann_ascend_c.md)。

### J. 大模型 GPU 编程

- GEMM/Matmul、Softmax、LayerNorm 和 Attention 等核心算子。
- Tiling、片上存储复用与 HBM 流量。
- Fused Kernel、Persistent Kernel、Group GEMM。
- Tensor Core、TMA 等硬件特性与编程抽象。
- FlashAttention 作为 IO-aware Tiling 的代表性案例。

目前周08.pdf 覆盖部分 Triton Fused Attention 示例；第 13–14 周 NVIDIA 原版大模型讲义尚未取得。FlashAttention 论文作为外部补充，不能冒充课堂重点。对应笔记：[llm_gpu_programming_flashattention.md](knowledge/llm_gpu_programming_flashattention.md)。

## 三、材料缺口

1. CUDA 编程第 5 课（课程周次 6）讲义。
2. 第 11–12 周国产 GPU/CANN 讲义。
3. 第 13–14 周 NVIDIA 大模型 GPU 编程原版讲义。
4. 第 15 周总复习资料。
5. 教师习题、作业题、标准答案。
6. 若有历年期末试题和评分标准，也请单独提供。

周07.pdf 的目录中出现“23年期中考试讲解”字样，但当前文件检查未发现独立的历史试题与标准答案，暂不将其计作可用题库。

## 四、复习优先级建议

- **核心基础**：CUDA 执行模型、Warp/SIMT、存储层次、访存合并、Shared Memory/Tiling、同步、分支分歧。
- **架构理解**：SM/SIMT 微架构、调度、Scoreboard、Operand Collector、NoC/L2/DRAM。
- **编程模型对比**：CUDA、OpenCL、OpenACC、OpenMP、MPI。
- **新型编程抽象**：Triton、TileLang、cuTile、CANN/Ascend C。
- **大模型算子**：GEMM、Softmax、Attention、Fusion、IO-aware Tiling。

优先级是复习组织建议，不代表教师公布的分值权重。

## 五、教师 Gitee 项目给出的直接考试线索

- **明确提示**：NutShellGPUbackend 的 [GuidanceHW2Basic.md §4.1](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/GuidanceHW2Basic.md) 将 RTL_NUM_LANES=4 解释为“与期末考试 4-lane 手算题同构”。
- **对应复习**：NutShellGPU 的 [03_NSM_SIMT核心微结构.md §4.7](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/03_NSM_SIMT核心微结构.md) 有 4-lane 嵌套分支和 SIMT Stack 轨迹要求。
- 因此 SIMT 分支分歧、active mask、SIMT Stack 和 reconvergence 应列为最高优先级的手算训练内容。
- **限制**：HW2 的 SIMT Stack Depth=8 是作业规格，不是期末固定条件；目前没有教师公布的完整考试题干或分值。
- 更完整的教师批注与推断边界见 [TEACHER_NOTES_EXAM_MAP.md](TEACHER_NOTES_EXAM_MAP.md)。

## 六、SIMT 分支与再收敛：课堂页码映射

| 知识点 | 课堂来源（PDF 页码） | 对应教师 Gitee 来源 | 当前优先级 |
|---|---|---|---|
| Warp 调度单位、32-thread Warp、Warp 内 SIMD | 周05.pdf pp.4–8 | NutShellGPU 01/03 册 | A |
| Control Divergence 定义与简单例子 | 周05.pdf pp.9–10 | NutShellGPU 03 册 §4.3 | A |
| Per-Warp Reconvergence Stack、PC/RPC/Active Mask | 03周.pdf pp.46–47 | NutShellGPU 03 册 §§4.1–4.3 | A |
| 嵌套控制流与 PTX SIMT Stack 操作 | 9-10周.pdf pp.20–23 | NutShellGPU 03 册 §§4.2–4.7 | A |
| Reconvergence point 与 IPDOM | 9-10周.pdf pp.24–25 | NutShellGPU simt_stack.sv 教学注记 | A |
| SIMT Stack 在分支收敛时的隐式同步/线程合并 | 11周2.pdf p.26 | NutShellGPU 03 册 §4 | B |

注意：03周 PPT 的 T1–T4 示例、9-10周 PPT 的 PTX 示例、NutShellGPU 03 册 §4.7 的 A/B/F/C/D/E/G mask 路径是不同来源的示例，不能合并成一题或互相替换。完整映射和实现核查见 TEACHER_NOTES_EXAM_MAP.md §11–12。

## 七、访存合并与 Shared Memory Bank Conflict：课堂/教师项目映射

| 知识点 | 课堂来源（PDF 页码） | 教师 Gitee 来源 | 考试优先级 |
|---|---|---|---|
| DRAM Burst Section 与 Coalesced/Un-coalesced Loads | 周05.pdf pp.32–35 | NutShellGPU 04 册 §3；HW1 Guidance §4.7 | A |
| Row-major、矩阵乘法访问映射 | 周05.pdf pp.36–39 | HW1 Guidance §4.4、tiny_lenet kernels.cu | A |
| Shared Memory Tiling / Data Reuse | 周05.pdf p.40 及后续 Tiling 部分 | HW1 Guidance §4.7 | A |
| Shared Memory Bank Conflict | 03周.pdf pp.96–98 | NutShellGPU 04 册 §2 | A |
| Register File Bank Conflict / Operand Collector | 03周.pdf pp.53–55；9-10周.pdf 相关 One/Two/Three-Loop 章节 | NutShellGPU 03 册、RTL operand_collector.sv | A |

来源差异必须保留：03周.pdf p.97 对 Shared 同址访问的文字与 NutShellGPU 04 册 §2.2/NVIDIA 官方广播规则不一致；HW1 §4.7 的“按 co 维度相邻”与其 §4.4 参考 Kernel 的 ox-fastest 线性映射也需要按具体张量地址核对。详见 TEACHER_NOTES_EXAM_MAP.md §14。

## 八、Warp Scheduling / Scoreboard / Operand Collector / Replay 映射

| 知识点 | 课堂来源（PDF 页码） | 教师 Gitee 来源 | 优先级 |
|---|---|---|---|
| Warp issue、Round-Robin Priority | 03周.pdf pp.39–44；9-10周.pdf pp.66–75 | NutShellGPU 03 册 §5 | A |
| Scoreboard、RAW/WAR/WAW、depvec | 03周.pdf pp.49–50；9-10周.pdf pp.91–104 | NutShellGPU 03 册 §6、scoreboard.sv | A |
| Three-Loop Approximation、延迟隐藏 | 9-10周.pdf pp.106–117 | NutShellGPU 03 册 §5–8 | A |
| Operand Collector、RF Bank arbitration | 03周.pdf pp.53–55；9-10周.pdf pp.141–145、163 | NutShellGPU 03 册 §7–8、operand_collector.sv | A |
| Instruction Replay / Structural Hazards | 9-10周.pdf pp.182–190 | NutShellGPU 03 册 §5、04 册访存 replay 规则、operand_collector.sv 注释 | A |

参数差异：03周.pdf p.53 画出 4 个 Collector Units；NutShellGPU 03 册和 operand_collector.sv 使用 8 个。题目指定模型后再代入，不把其当成通用硬件常数。详见 TEACHER_NOTES_EXAM_MAP.md §15。

## 九、GPU 总体架构 / NoC / L2 / DRAM 映射

| 知识点 | 课堂来源（PDF 页码） | 教师 Gitee 来源 | 优先级 |
|---|---|---|---|
| GPU 总体层次：SIMT Cluster/Core、互连、访存与 DRAM | 03周.pdf pp.8–9、34–37 | NutShellGPU 00 册 §2–4 | A |
| Register/Shared/L1/Constant 存储层次 | 03周.pdf pp.94–100；04周.pdf pp.82–86 | NutShellGPU 00 册 §§3、6；04 册 §§1–6 | A |
| CTA Work Distributor / CTA 调度 | 03周.pdf pp.102–103 | NutShellGPU 00 册 §4.1 | A |
| NoC 拓扑、flit、virtual channel、仲裁 | 03周.pdf p.9、p.34（课堂为高层示意） | NutShellGPU 00 册 §4.3；04 册 §8 | A |
| Memory Partition、L2 slice、地址映射 | 03周.pdf p.9、p.34（高层结构） | NutShellGPU 00 册 §4.4；04 册 §§7、9 | A |
| DRAM Channel/Bank/Burst 与片外带宽 | 周05.pdf pp.24–30 | NutShellGPU 00 册 §3；04 册 §§11–12 | A |
| FR-FCFS、Row hit/miss 与 DRAM 时序 | 周05.pdf pp.24–30（概念） | NutShellGPU 04 册 §§11–12 | A |

边界：课堂 PPT 对 NoC/L2 的内部协议展开有限；flit/VC、L2 slice 参数、XOR MP hash、FR-FCFS 是 NutShellGPU 规格补充。NutShellGPU 的 Fermi/Kepler 教学基线参数不可泛化为所有 GPU。详见 TEACHER_NOTES_EXAM_MAP.md §16。

## 十、CUDA 索引、同步与并行计算模式

| 知识点 | 课堂来源（PDF 页码） | 教师 Gitee 来源 | 优先级 |
|---|---|---|---|
| Host/Device、Grid/Block/Thread、1D index | 04周.pdf pp.24–28 | NutShellGPU 01 册 §§1–2 | A |
| 2D Grid、Row-major、Pitch 与边界检查 | 04周.pdf pp.48–52；周05.pdf pp.68–71 | NutShellGPU 01 册 §2 | A |
| Warp 线程线性化与 Lane 分组 | 周05.pdf pp.4–6 | NutShellGPU 01 册 §2 | A |
| Register/Shared/Global/Constant scope 与 lifetime | 04周.pdf pp.82–86 | NutShellGPU 01 册 §3 | A |
| __syncthreads / CTA barrier | 04周.pdf p.107；pp.114–116 | NutShellGPU 01 册 §7.1 | A |
| Atomic / MEMBAR / 跨 CTA 通信 | 04周.pdf p.27（Atomic/Barrier 提及） | NutShellGPU 01 册 §§2.2、7.2–7.3；04 册 §13 | A |
| Tiled Matrix Multiplication 与任意尺寸处理 | 04周.pdf pp.88–118、120–133 | NutShellGPU 01 册 §§2–3 | A |
| Stencil / 1D、2D Convolution / Ghost Elements | 周05.pdf pp.43–64 | NutShellGPU 01 册 §3（地址空间） | A |
| Tiled Convolution / Halo / Data Reuse | 周05.pdf pp.56–64、79–88 | NutShellGPU 04 册 §§1–3（存储路径） | A |

来源边界：课程 PPT 讲解 CUDA API 与算法模式；NutShellGPU 01 册提供该教学架构的精确线程线性化、BAR.SYNC、MEMBAR 和 Atomic 语义。04周.pdf p.131 的文本提取显示右花括号先于 __syncthreads()，屏障位于输出有效性 if 之外，与 p.107 全 Block barrier 规则一致。详见 TEACHER_NOTES_EXAM_MAP.md §17。


## 十一、OpenCL / OpenACC / OpenMP / MPI / Multi-GPU

| 知识点 | 课堂来源（PDF 页码） | 核心抽象 / 需要掌握 | 优先级 |
|---|---|---|---|
| OpenCL Data Parallel Model | 周07.pdf pp.4–14 | NDRange、Work-group、Work-item、SPMD、Work-group barrier | A |
| OpenCL Device/Memory/Host API | 周07.pdf pp.15–33 | Compute Unit/PE、Global/Constant/Local/Private、Context、Queue、Buffer、Kernel launch | A |
| OpenACC | 周07.pdf pp.35–57 | pragma、copyin/copyout、parallel vs kernels、Gang/Worker | A |
| OpenMP | 周07.pdf pp.60–70 | shared-memory Thread Team、parallel/parallel for、shared/private、barrier/critical/single | A |
| Multi-GPU CUDA APIs | 周07.pdf pp.72–88 | cudaSetDevice、Peer Access、cudaMemcpyPeerAsync、Unified Addressing | A |
| Multi-GPU scheduling patterns | 周07.pdf pp.89–100 | Batch vs Cooperative、OpenMP Host Threads + Streams、Cooperative Multi-Device Launch 条件 | A |
| MPI Process Model | 周07.pdf pp.103–117、147 | Process/Rank/Communicator、Send/Recv、Barrier、Collectives | A |
| MPI Stencil / Domain Decomposition | 周07.pdf pp.119–130、132–146 | Z-axis decomposition、Halo/Ghost、MPI_Sendrecv、MPI+CUDA Host staging、Streams | A |

比较边界：
- OpenMP 是课件中的单机共享内存线程模型；MPI 是分布式进程/消息传递模型。
- 周07.pdf pp.72–100 的 OpenMP 用法是 Host Threads 管理多块 CUDA GPU，不是 OpenMP target offload。
- MPI+CUDA 详细 Stencil 示例使用 Host Buffer 的 D2H/MPI/H2D 路径；没有证据表明课件示例使用 GPU-aware MPI。
- 课件的 Cooperative Multi-Device Launch 限制属于该特殊机制，不应泛化为普通 Multi-GPU 程序的必要条件。

详见 TEACHER_NOTES_EXAM_MAP.md §18 与 knowledge/parallel_programming_models_opencl_openacc_openmp_mpi.md。
