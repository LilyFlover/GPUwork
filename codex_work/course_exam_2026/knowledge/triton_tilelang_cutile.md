# Triton、TileLang 与 cuTile：Tile 编程复习笔记

- 版本：v0.1
- 日期：2026-12-05（Asia/Shanghai）
- 类型：课堂讲义整理 + 官方文档补充
- 来源层级：周08.pdf 为课堂来源；Triton / TileLang / NVIDIA cuTile 文档为外部补充
- 考试边界：大纲将第10周列为 Tile 编程（Triton、TileLang、cuTile）。周08.pdf 提供 Triton 教程较多、TileLang 简介和 cuTile Python 入门；未取得第13–14周教师大模型原版讲义，因此不把本笔记的扩展内容标成教师必考要求。

## 1. Tile 编程的核心思想

SIMT 编程通常由程序员组织 Thread、Warp、Block，并显式考虑线程索引、同步和数据访问。Tile 编程则把一块多维数据作为更高层的计算对象，程序员描述 tile 的加载、变换、矩阵运算、归约和存储，编译器负责将这些操作映射到具体线程、Warp、Shared Memory、Tensor Core 或异步搬运机制。

Tile 不是“一个线程”，而是一个具有形状和数据类型的数据块。Tile 编程并没有消除硬件资源约束；它把部分低层映射工作交给编译器，同时允许程序员通过 Tile 大小、数据布局和流水策略影响性能。

## 2. Triton：Program Instance 与块级计算

课堂来源：周08.pdf（第七课《大模型的GPU编程》）。

### 2.1 教程覆盖范围

周08.pdf p.5 列出：
- Vector Addition；
- Fused Softmax；
- Matrix Multiplication；
- Low-Memory Dropout；
- Layer Normalization；
- Fused Attention；
- Libdevice；
- Group GEMM；
- Persistent Matmul。

### 2.2 Fused Softmax

课堂来源：周08.pdf pp.12–21。

- Softmax 将输入向量映射为概率分布；课程示例强调 fused softmax 只读取输入一次，在片上完成必要计算。
- 周08.pdf p.14 说明每个 Block 的元素数需要是 2 的幂；输入行长度不是 2 的幂时，需要 padding，并对无效元素的内存操作进行 mask/guard。
- Fused kernel 的价值在于把多个操作融合，减少中间结果反复写回/读取 Global Memory。
- Triton 官方教程把 Fused Softmax 作为带宽受限算子的示例，并说明其示例针对行可放入 GPU SRAM 的矩阵形状；不能把该性能结论推广到任意行宽和任意硬件。

**答题模板：**选择不小于实际长度的 2 的幂 BLOCK_SIZE → 构造索引 → 对越界位置施加 mask → 计算稳定 Softmax（减去行最大值、exp、求和、归一化）→ 写回有效元素。

例如长度为 1000 的一行，可取 BLOCK_SIZE=1024；索引 1000–1023 不属于有效输入，必须屏蔽，不能越界读写。

### 2.3 Matrix Multiplication 与 L2 局部性

课堂来源：周08.pdf pp.23–33。

- 将矩阵乘法拆为 M/N/K 方向的 Block/Tiles。
- 每个 Triton Program Instance 负责一个输出 Tile，并在 K 方向循环累加。
- 课程讲义介绍多维指针运算、Block-level matrix multiplication、Program Re-ordering 和自动调优。
- p.27–28 介绍 grouped ordering：改变输出 Tile 的计算顺序，使相邻计算更可能复用 A/B 的数据，提高 L2 cache hit rate。

不要把 grouped ordering 理解成减少数学上的乘加次数；它主要改变数据访问与调度顺序，改善缓存局部性。

### 2.4 Fused Attention、Group GEMM 与 Persistent Matmul

课堂来源：周08.pdf pp.44–68。

- Fused Attention：讲义引用 FlashAttention，强调通过 Tiling 和 Recomputation 减少显存访问。
- Group GEMM：固定数量 CTA 处理一组 GEMM，讲义指出调度可在 Device 侧静态完成。
- Persistent Matmul：讲义展示 naive、persistent 和 TMA-based 方法；p.62 的示例注明只支持 Compute Capability ≥ 9.0 的 GPU。该限制属于该讲义示例，不应泛化为所有 persistent kernel 的必要条件。

## 3. TileLang

课堂来源：周08.pdf pp.104–106，仅提供 TileLang 入口与概览；细节以下属于官方文档补充。

- 官方入口：https://tilelang.com/
- TileLang 把 Tile 作为重要编程对象，支持在较高层次描述 GEMM 等计算。
- 官方 Overview 描述了从高层程序逐步 Lowering 到硬件相关可执行形式的过程，并介绍不同抽象层次的编程接口。
- 官方 Programming Guides 涉及 Global / Shared / Fragment 等数据层次、Tile copy、GEMM、软件流水和 autotuning。
- TileLang 项目和文档持续演进，复习时以概念为主；具体 API、后端和性能特性要记录版本，不把当前最新文档全部视为教师讲授内容。

外部补充：
- Overview：https://www.tilelang.com/get_started/overview.html
- Programming Guides：https://www.tilelang.com/programming_guides/overview.html

## 4. NVIDIA cuTile / CUDA Tile

课堂来源：周08.pdf pp.107–116。

### 4.1 cuTile Python 的课程抽象

- cuTile Python 是面向 NVIDIA GPU 的 Tile 编程模型与 Python DSL。
- 以 `@ct.kernel` 标记 Kernel 入口；Host 侧通过 `ct.launch()` 将 Kernel 排入 GPU 执行。
- Tile 是 Block-local、不可变的多维数据集合。
- 使用 `ct.load()` 和 `ct.store()` 在全局 Array 与 Tile 之间搬运数据。
- Tile 支持 shape、dtype、reshape、transpose、算术运算、matmul、mma、reduce 等操作。
- 课程 p.111 提到 Python API、C++ 扩展及 AST → Tile IR → cubin 的编译流程。

### 4.2 Array 与 Tile 的区别

NVIDIA 官方 cuTile Python 文档进一步说明：

| 对象 | 存储/性质 | 主要用途 |
|---|---|---|
| Array | 位于 Global Memory；可变；具有物理、可能带 stride 的布局 | Kernel 输入/输出 |
| Tile | Kernel 内的不可变值；本身没有独立物理存储布局；形状需满足编译期约束 | 片上计算、变换、矩阵运算与归约 |

官方示例使用 `@ct.kernel`、`ct.bid()`、`ct.load()`、`ct.store()` 和 Host 侧 `ct.launch()`。

官方文档：https://docs.nvidia.com/cuda/cutile-python/

### 4.3 与 CUDA SIMT 的关系

- SIMT Kernel 由 Thread 执行，程序员常显式计算 Thread/Block/Grid 索引。
- Tile Kernel 由 Block 在逻辑 Grid 上并行执行，但 Kernel 内以 Tile 为主要数据操作对象。
- Tile 编程降低了部分显式线程级映射负担，便于表达矩阵乘、归约和数据搬运；底层仍由编译器映射到 GPU 资源。
- Tile Kernel 的 Host 侧内存分配、数据传输和 Kernel launch 仍使用 CUDA 程序的外围执行流程。

## 5. 高频比较

| 维度 | CUDA SIMT | Triton | TileLang | cuTile Python |
|---|---|---|---|---|
| 主要抽象 | Thread / Warp / Block | Program Instance / Tensor Block | Tile / Tile Ops / Pipeline | Array / Tile / Tile Kernel |
| 典型入口 | `__global__` Kernel | `@triton.jit` | TileLang DSL Kernel | `@ct.kernel` |
| 典型数据操作 | 标量/向量线程操作 | `tl.load/store`、算术、reduce、dot | Tile copy、GEMM、pipeline | `ct.load/store`、tile ops、matmul |
| 映射控制 | 较显式 | 编译器与参数共同决定 | 由 DSL/编译器及调度参数共同决定 | 编译器负责较低层映射 |
| 复习重点 | 索引、同步、内存层次 | Mask、Tile、Fusion、Tuning | Tile、数据搬运、流水 | Tile 语义、launch、Array/Tile 区别 |

## 6. 易错点

1. Tile 不等于 Thread，也不等于 Shared Memory；Tile 是编程抽象，实际存储与映射由编译器/硬件执行模型决定。
2. Triton Fused Softmax 的 padding 位置必须使用 mask，不能只把 BLOCK_SIZE 扩大就直接读取。
3. Kernel Fusion 减少中间数据往返 Global Memory，但不自动保证所有形状都更快。
4. Grouped ordering 改善缓存局部性，不改变 GEMM 的数学结果或理论乘加次数。
5. cuTile 的 Array 与 Tile 不同：Array 是全局内存数据对象，Tile 是 Kernel 内不可变计算值。
6. cuTile / TileLang 的最新 API 可能变化；课程复习以抽象和讲义示例为主。
7. 课程讲义 p.62 的 CC≥9.0 是特定 TMA persistent matmul 示例的支持条件，不是所有 Tile Kernel 的通用要求。

## 7. 考试练习方向

- 给定行长度，选择 Softmax BLOCK_SIZE 并指出需要 mask 的索引范围。
- 解释为什么 fused softmax 可以减少中间 Global Memory 流量。
- 给定 GEMM 维度，说明 M/N/K Tile 分块与 K 循环累加。
- 解释 grouped ordering 为什么可能改善 L2 hit rate。
- 比较 SIMT Thread 与 Tile 的编程抽象。
- 区分 cuTile Array 与 Tile，并写出 Kernel launch 的 Host/Device 职责。

## 8. 来源与版本

- 课堂：周08.pdf pp.1–117（尤其 pp.5、12–21、23–33、44–68、70–100、104–116）。
- Triton Tutorials：https://triton-lang.org/main/getting-started/tutorials/ ，访问日期 2026-12-05。
- Triton Fused Softmax：https://triton-lang.org/main/getting-started/tutorials/02-fused-softmax.html ，访问日期 2026-12-05。
- Triton Matrix Multiplication：https://triton-lang.org/main/getting-started/tutorials/03-matrix-multiplication.html ，访问日期 2026-12-05。
- TileLang Overview：https://www.tilelang.com/get_started/overview.html ，访问日期 2026-12-05。
- NVIDIA cuTile Python：https://docs.nvidia.com/cuda/cutile-python/ ，访问日期 2026-12-05。
- CUDA Tile Programming Guide：https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/writing-tile-kernels.html ，访问日期 2026-12-05。
