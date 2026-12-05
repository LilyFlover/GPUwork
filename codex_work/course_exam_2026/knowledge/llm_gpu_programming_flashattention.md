# 大模型 GPU 编程与 FlashAttention 复习笔记

- 版本：v0.1
- 日期：2026-12-05（Asia/Shanghai）
- 类型：课程大纲范围 + 课堂周08示例 + 同行评审论文补充
- 课堂来源状态：02周-2026秋.pdf p.6 将第13–14周列为“大模型（NVIDIA 原版教案）”；该教师原版讲义尚未取得。周08.pdf pp.44–51 已通过 Triton Fused Attention 引入 FlashAttention。
- 证据边界：FlashAttention 论文为外部研究补充；不可把论文的所有算法推导和性能数据标成教师明确讲授或考试必考。

## 1. 大模型 GPU 编程为什么关注算子与数据移动

课程大纲将大模型 GPU 编程放在第13–14周。周08.pdf 已展示 Triton 的 Fused Softmax、Matrix Multiplication、LayerNorm、Fused Attention、Group GEMM 和 Persistent Matmul。

Transformer 计算中的典型 GPU 算子包括：
- GEMM / Matrix Multiplication；
- Softmax；
- Layer Normalization；
- Attention；
- 数据布局变换、融合和归约。

优化不仅是减少 FLOPs，还要关注 Global Memory / HBM 与片上 SRAM 之间的数据搬运、临时张量的存储和 Kernel Launch 开销。

## 2. 标准 Attention 的计算路径

对输入 Q、K、V，单头 Attention 的核心计算可写为：

~~~text
S = Q K^T / sqrt(d)
P = softmax(S)
O = P V
~~~

其中 Q、K、V 的序列长度为 N、特征维度为 d 时，S 和 P 的形状为 N×N。朴素实现通常需要显式产生或物化较大的中间注意力矩阵，造成额外的 HBM 写入和读取；序列长度增加时，中间矩阵存储量按 N² 增长。

## 3. FlashAttention：IO-aware exact attention

论文：Tri Dao 等，FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness，NeurIPS 2022。

核心思想：
- 通过 Tiling 将 Q、K、V 分成适合片上 SRAM 的块。
- 分块计算 QKᵀ，并对 Softmax 做分块/在线归约。
- 不把完整 N×N attention matrix 写入 HBM 再读回。
- 将必要的中间统计量保留并更新；反向传播时可重计算部分中间值，以减少 HBM 流量。
- 把 Attention 的多个阶段融合在更少的 Kernel/数据往返中。

### 3.1 它优化了什么，没有优化什么

- **减少 HBM IO：**这是论文最重要的性能动机。
- **降低额外中间存储：**论文指出 FlashAttention 在输入和输出之外只需要 O(N) 的额外内存，而不是显式存储 O(N²) 注意力矩阵。
- **保持精确 Attention：**FlashAttention 不是通过近似稀疏化来改变 Attention 数学结果。
- **计算量仍然是二次序列长度量级：**标准精确 Attention 的主计算 FLOPs 仍为 O(N²d)；它主要降低 IO 和中间存储，并不把精确 Attention 的算术复杂度变成线性。

论文分析给出的 HBM access 复杂度，在其假设条件下，标准 Attention 为 Θ(Nd + N²)，FlashAttention 为 Θ(N²d²/M)，其中 M 表示 SRAM 容量（按论文模型定义）。复习时优先理解“分块、在线 Softmax、避免物化 N×N 矩阵、减少 HBM 访问”，不要在未给出模型假设时机械套用复杂度式。

## 4. 与 Triton / Tile 编程的联系

- 周08.pdf pp.44–51 用 Triton Fused Attention 引入 FlashAttention。
- Triton 把矩阵块、归约和融合写成高层 Kernel；FlashAttention 的算法思想则要求设计 Q/K/V Tile、在线 Softmax 和数据复用。
- Tile 编程为描述分块计算和片上数据复用提供了较高层抽象。
- Tile 大小、流水阶段、寄存器/Shared Memory 占用和设备架构会影响性能；不存在适用于所有模型形状的单一最优 Tile。

## 5. 高频问法

1. 为什么朴素 Attention 的中间存储会随序列长度呈 N² 增长？
2. FlashAttention 如何利用 Tiling 减少 HBM 读写？
3. Online Softmax 的作用是什么？
4. 为什么 FlashAttention 可以在增加部分重计算的同时减少运行时间？
5. FlashAttention 改变的是计算复杂度、IO 复杂度，还是两者都改变？
6. 它与 Triton Fused Attention、Tile 编程之间是什么关系？

## 6. 易错点

- 不要说 FlashAttention 把精确 Attention 的 FLOPs 从 O(N²d) 变成 O(Nd)；其核心是减少 HBM IO 和中间矩阵物化。
- 不要把 FlashAttention 说成近似 Attention；原始论文提出的是 exact attention。
- 不要把论文中的加速比直接当成所有 GPU/序列长度的固定结果。
- 不要把第13–14周教师原版讲义缺失这一事实隐藏起来；本笔记是课堂部分内容加论文补充。

## 7. 来源

- 课程大纲：02周-2026秋.pdf pp.6、18。
- 课堂引入：周08.pdf pp.44–51。
- Dao et al., FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness, NeurIPS 2022：
  - https://proceedings.neurips.cc/paper_files/paper/2022/hash/67d57c32e20fd0a7a302cb81d36e40d5-Abstract.html
  - https://arxiv.org/abs/2205.14135
- 访问日期：2026-12-05。
