# Memory Coalescing（访存合并）

- 版本：v0.1
- 状态：第一份课程知识样板；尚未与教师习题/标准答案核对
- 课堂来源：周05.pdf，第 31–40 页（第四课：CUDA 编程（二））
- 外部核对：NVIDIA CUDA C++ Programming Guide，2.3 Writing SIMT Kernels；CUDA C++ Best Practices Guide

## 1. 核心概念

Memory Coalescing 指同一个 Warp 执行一条全局内存读写指令时，硬件把多个线程发出的地址请求尽可能合并为较少的内存访问事务，从而减少未被有效使用的数据传输，提高 Global Memory 带宽利用率。

判断重点不是“代码里有没有数组访问”，而是：

- 一个 Warp 中各 Lane 在同一条 load/store 指令上访问了哪些地址？
- 这些地址覆盖了多少个内存 segment？
- 实际请求的数据字节数与传输字节数之比如何？
- 地址是否对齐，是否存在跨 segment 边界？

**最重要的直觉：**相邻 Lane 访问相邻或集中在少数内存 segment 中的数据，通常更容易实现高效合并；Lane 之间的访问跨度很大时，可能需要更多事务，造成带宽浪费。

## 2. 课堂讲义模型

周05.pdf 的讲解顺序：

- 第 32 页：DRAM Burst 的系统视角。地址空间被划分为 Burst Sections；访问一个位置时，同一 Section 中的其他位置也会被传输。
- 第 33 页：Coalesced Loads。讲义用多个线程访问同一 Burst Section 的例子解释合并访问。
- 第 34 页：Un-coalesced Loads。访问分散到多个 Burst Section 时，需要多个 DRAM 请求，并可能传输未被线程使用的字节。
- 第 35 页：给出一种易于识别的索引形式：数组下标可写成“与 threadIdx.x 无关的项 + threadIdx.x”时，相邻 Lane 通常访问连续位置。
- 第 36 页：二维 C 数组在内存中按线性地址存储；图示解释 Row-major 布局。
- 第 37–39 页：矩阵乘法访问示例。给定讲义中的线程映射，B 的访问是合并的，而 A 的访问没有合并。
- 第 40 页：通过线程协作加载输入 Tile，为后续 Tiled Matrix Multiplication 做准备。

这套 Burst Section 模型是课堂用来建立直觉的抽象。做课堂题时，若题目明确给出 Burst Section 大小和地址布局，应按题目条件计算。

## 3. 现代 CUDA 文档中的 Segment 模型

NVIDIA 当前 CUDA Programming Guide 的 SIMT Kernel 章节用 32-byte memory segments 描述全局内存合并访问。对常见的 32-thread Warp、每线程读取一个 4-byte float 的简化例子：

- 总请求数据量：32 × 4 B = 128 B。
- 若首地址按 32 B 对齐且 Lane 连续访问，地址范围覆盖 4 个 32-byte segments。
- 若访问跨越更多 segment，事务数量会增加。
- 若每个 Lane 的地址都落在不同 segment，最坏情况下可能需要 32 个 segment 事务。

这只是一个明确给定 Warp 宽度、访问宽度和 32-byte segment 的简化计算模型。实际硬件的请求合并、缓存路径和事务行为还受架构代际、指令类型、对齐和访问模式影响。

### 简化计算公式

若第 l 个 Lane 访问的首字节地址为：

\[
a_l = a_0 + l \cdot s \cdot w
\]

其中：

- \(l\)：Lane 编号；
- \(s\)：以元素为单位的访问步长；
- \(w\)：每个元素的字节数；
- \(a_0\)：首 Lane 的起始地址。

给定 segment 大小 \(S\)，该访问模式覆盖的 segment 数可按下式估算：

\[
N_{\mathrm{seg}} =
\left|
\left\{
\left\lfloor \frac{a_l}{S} \right\rfloor
\;|\; l=0,\ldots,W-1
\right\}
\right|
\]

其中 \(W\) 为题目给定的 Warp 宽度。该公式统计地址集合覆盖的 segment 数；实际题目还需遵循题目给定的事务规则和对齐条件。

## 4. 典型访问模式

假设题目明确给定：

- Warp 宽度 \(W=32\)；
- 每 Lane 读取一个 float，\(w=4\) B；
- segment 大小 \(S=32\) B；
- 首地址 32 B 对齐。

| 模式 | 地址步长 | 地址跨度 | 覆盖 segment 数（此简化条件下） | 直观结论 |
|---|---:|---:|---:|---|
| 连续访问 | 1 个 float | 128 B | 4 | 高效合并 |
| 跨 2 个 float 访问 | 2 个 float | 252 B | 8 | 事务数增加 |
| 跨 8 个 float 访问 | 8 个 float | 996 B | 32 | 严重分散 |

若首地址未对齐，覆盖的 segment 数可能进一步增加。例如连续 32 个 float 从地址偏移 4 B 开始，访问范围会跨越 5 个 32-byte segments，而不是 4 个。

## 5. 二维数组与线程映射

对于 Row-major 二维数组：

\[
\operatorname{addr}(A[row][col])
= \operatorname{base} + (row \cdot width + col)\cdot sizeof(T)
\]

- 若相邻 Lane 的 col 连续增加，访问通常连续。
- 若相邻 Lane 的 row 连续增加而 col 固定，访问步长通常为 width 个元素，可能形成跨行的 Strided Access。
- 因此，数据布局和线程到数据元素的映射必须一起分析。

周05.pdf 第 37–39 页的矩阵乘法例子中，给定的线程映射使 B 的访问合并，而 A 的访问不合并。不要脱离该例子的索引表达式，直接背诵“A 一定不合并、B 一定合并”。

## 6. 如何优化

- 优先让相邻 Lane 访问相邻或集中在少数 segment 中的数据。
- 根据 Row-major/Column-major 布局选择合适的线程映射。
- 对矩阵转置、跨行访问等模式，可考虑先以合并方式加载到 Shared Memory，再在片上重排后计算。
- Tiling 通过提高数据复用率减少重复的 Global Memory 访问；它与 Coalescing 相关，但不是同一个概念。
- 注意 Shared Memory 的 Bank Conflict 是另一类问题，不应与 Global Memory Coalescing 混为一谈。

## 7. 常见易错点

1. **把 Burst Section 当成所有 GPU 的固定事务大小。**课堂模型用于解释原理；现代设备的 segment/transaction 规则要看官方文档和题目假设。
2. **只看源代码中的数组下标，不看 Lane 映射。**同一个数组表达式在不同线程映射下可能产生不同访问模式。
3. **把连续访问等同于绝对只有一次事务。**32 个 Lane 各读取 4 B 时，按 32 B segment 模型，完全对齐的连续访问也覆盖 4 个 segments。
4. **忽略对齐。**连续访问若跨 segment 边界，事务数量可能增加。
5. **把 Coalescing 与 Cache Hit、Shared Memory Bank Conflict 混淆。**它们会相互影响性能，但描述的是不同机制。
6. **不写明题目条件。**Warp 宽度、每线程访问字节数、segment/burst 大小、起始对齐和访问步长都会影响计算。

## 8. 典型考试分析步骤

遇到访存合并计算题时：

1. 写出 Warp 宽度、Lane 编号和每 Lane 访问的元素。
2. 将每个 Lane 的元素下标换算为字节地址。
3. 标明每个访问地址所在的 segment/burst section。
4. 去重统计覆盖的 segment 数或按题目定义统计事务数。
5. 计算有效数据量与传输量，解释带宽利用率。
6. 给出更好的线程映射或 Tiling 方案，并说明它为什么减少事务或提高数据复用。

## 9. 题型模板（自拟，非教师原题）

- 给定 32 个 Lane 的地址表达式、float 大小、segment 大小和首地址，计算覆盖的 segment 数。
- 比较连续访问与 stride access 的事务数量。
- 给定 Row-major 二维数组，判断 threadIdx.x 映射到 row 或 col 时哪种更容易合并。
- 解释矩阵乘法中为什么需要 Tiling/Shared Memory，以及它与 Coalescing 的关系。

这些只是题型模板，不是已取得的教师习题或标准答案。

## 10. 参考来源

### 课堂来源

- 周05.pdf，第 31–40 页。尤其第 32–35 页（Burst Section 与合并访问），第 36–39 页（Row-major 与矩阵乘法访问），第 40 页（输入 Tile 加载）。

### 官方来源

- NVIDIA CUDA C++ Programming Guide，2.3 Writing SIMT Kernels：  
  https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/writing-cuda-kernels.html
- NVIDIA CUDA C++ Best Practices Guide：  
  https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/
  - 重点查阅 Device Memory Spaces、Memory Access、Global Memory Coalescing 相关章节。

检索日期：2026-12-05。