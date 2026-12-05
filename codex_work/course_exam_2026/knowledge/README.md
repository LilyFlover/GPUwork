# 知识库索引

本目录保存按课程知识域整理的自写知识条目。每篇条目应标注课堂讲义页码、外部来源、适用条件和常见误区。

## 已建立

- [Memory Coalescing / 访存合并](memory_coalescing.md)：第一份样板笔记；对应周05.pdf 第 31–40 页，并与现代 CUDA 官方文档交叉核对。

## 后续建议条目

1. CUDA 执行模型：Host/Device、Grid/Block/Thread、Kernel Launch。
2. GPU 存储层次：Register、Shared、Local、Global、Constant、L1/L2。
3. Warp/SIMT 执行与 Branch Divergence。
4. Tiling、Shared Memory 与矩阵乘法。
5. SM 调度、Scoreboard、Operand Collector 与延迟隐藏。
6. Triton、TileLang、cuTile 的 Tile 编程抽象。
7. CANN / Ascend C 编程模型。
8. GEMM、Softmax、Attention 与 IO-aware Tiling。

## 条目规范

- 区分“课堂讲义口径”“现代官方文档口径”和“研究扩展”。
- 保留原始文件名和页码；外部来源保留 URL、章节和版本/访问日期。
- 不把特定 GPU 代际的参数写成所有 GPU 的固定规律。
- 若来源之间存在简化或差异，明确解释，不静默覆盖。
- 自拟题必须标记 GENERATED；教师原题必须能回溯到原文件。