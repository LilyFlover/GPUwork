# 知识库索引

本目录保存按课程知识域整理的自写知识条目。每篇条目应标注课堂讲义页码、外部来源、适用条件和常见误区。

## 已建立

- [Memory Coalescing / 访存合并](memory_coalescing.md) v0.2：周05.pdf pp.32–40；NutShellGPU 04 册 §3。
- [Shared Memory Bank Conflict](shared_memory_bank_conflict.md) v0.1：03周.pdf pp.96–98；NutShellGPU 04 册 §2。
- [4-lane SIMT 分支与再收敛](simt_branch_reconvergence_4lane.md) v0.2：03周.pdf pp.36–48、9-10周.pdf pp.20–25；NutShellGPU 03 册 §4。
- [Warp Scheduler / Scoreboard / Operand Collector](warp_scheduler_scoreboard_operand_collector.md) v0.1：03周.pdf pp.39–55、9-10周.pdf 相关章节；NutShellGPU 03 册 §§5–8。
- [GPU 总体架构、NoC、L2 与 DRAM](gpu_overview_noc_l2_dram.md) v0.1：02周-2026秋.pdf pp.5–6、03周.pdf pp.8–9/34–37/94–103、周05.pdf pp.24–30；NutShellGPU 00/04 册。
- [CUDA 线程索引、同步与 Tiled Parallel Patterns](cuda_indexing_sync_tiled_patterns.md) v0.1：04周.pdf pp.24–28/48–52/82–86/107/114–133、周05.pdf pp.4–14/44–64/68–73/79–88；NutShellGPU 01/04 册。
- [OpenCL / OpenACC / OpenMP / MPI / Multi-GPU](parallel_programming_models_opencl_openacc_openmp_mpi.md) v0.1：周07.pdf pp.4–147。
- [Triton / TileLang / cuTile](triton_tilelang_cutile.md) v0.1：周08.pdf pp.1–117；Triton、TileLang、NVIDIA cuTile 官方文档补充。
- [CANN / Ascend C](cann_ascend_c.md) v0.1：课程大纲 pp.6、16；华为官方 Ascend C 文档补充，教师第11–12周讲义尚缺。
- [大模型 GPU 编程 / FlashAttention](llm_gpu_programming_flashattention.md) v0.1：周08.pdf pp.44–51；FlashAttention NeurIPS 2022 论文补充，教师第13–14周讲义尚缺。

## 后续建议条目

1. CUDA 编程第 5 课（当前缺失讲义，取得后再整理）。
2. 第11–14周教师原版讲义和第15周总复习资料（取得后对照外部补充笔记校准）。
3. GEMM、Softmax、Attention 与 IO-aware Tiling 的计算题/综合题。
4. GPU 大模型训练/推理性能模型与总复习题型。

## 条目规范

- 区分“课堂讲义口径”“NutShellGPU 教师规格口径”“现代官方文档口径”和“研究扩展”。
- 保留原始文件名和页码；外部来源保留 URL、章节和版本/访问日期。
- 不把特定 GPU 代际的参数写成所有 GPU 的固定规律。
- 若来源之间存在简化或差异，明确解释，不静默覆盖。
- 自拟题必须标记 GENERATED；教师原题必须能回溯到原文件。
