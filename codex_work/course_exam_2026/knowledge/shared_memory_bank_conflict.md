# Shared Memory Bank Conflict（共享内存 Bank 冲突）

- 版本：v0.1
- 日期：2026-12-05（Asia/Shanghai）
- 类型：课程知识笔记（教师课堂 + Gitee 架构规格 + NVIDIA 官方文档对照）
- 考试相关性：高（课程架构讲义直接讲授；不是已确认的期末原题）
- 课堂来源：03周.pdf，PDF pp.96–98。
- 教师架构来源：NutShellGPU / NutShellGPU_spec/04_存储系统微结构.md §2。
- 作业提示：NutShellGPU / GuidanceHW1Basic.md §4.7（Shared Memory Tiling 是调优选项）。
- 官方对照：NVIDIA CUDA Programming Guide 2.3.4.2；CUDA Best Practices Guide 10.2.3.1。

## 1. 基本概念

Shared Memory 是 CTA 内线程可显式共享的片上 scratchpad。为了并行服务一个 Warp 的多个 Lane，Shared Memory 被划分成多个 Bank。

Bank conflict 的核心不是“多个 Lane 访问同一个 Bank”这么简单，而是：

- 多个 Lane 在同一条 Warp 访存指令中访问同一个 Bank；
- 且它们请求的是该 Bank 中不同的地址；
- 该 Bank 无法在一个服务周期内同时完成所有请求，需要拆分/串行处理。

相反，多个 Lane 读取同一个 Shared Memory 地址通常可通过 broadcast 完成，不应直接判为 bank conflict。

## 2. NutShellGPU 教学模型的 Bank 规则

来源：NutShellGPU 04 册 §2.1–2.3。

该模型设定：

- 32 个 Bank。
- 每个 Bank 宽 32 bit（4 Byte）。
- 每个 Bank 具有 1R1W 端口。
- 对 32-bit 访问，一 Lane 占用一个 Bank。
- 对 64-bit 访问，需占用两个相邻 Bank，并要求自然 8B 对齐。

Bank 映射公式：

~~~text
bank = (shared_byte_address / 4) mod 32
~~~

该公式描述 NutShellGPU 的模型参数；做题时若题目给出不同 Bank 数或 Bank 宽度，应按题目条件替换。

## 3. 冲突、广播和写入规则

NutShellGPU 04 册 §2.2 对一条 Warp 指令的活跃 Lane 集合规定：

1. 展开每 Lane 的 (addr,size)。
2. 计算每 Lane 占用的 Bank 集合。
3. 同一 Bank 被多个 Lane 请求：
   - 地址不同：bank conflict。
   - 地址全相同：读多播/广播，一拍读一次并向请求 Lane 返回；同址同宽 Store 合并为一次写；同址不同数据按 Lane 号最小者胜（这是 NutShellGPU 的确定性模型规则）。
4. 冲突时，模型的 Arbiter 按 Lane 号递增做贪心选择；当拍接受无冲突子集，其余 Lane 进入 replay 子集，下一拍重试。
5. 一个 Warp 访存的服务拍数按冲突分组数统计。

与现代 NVIDIA 官方语义对照：

- 同一 Warp 多个 Lane 读取同一个 Shared Memory 位置：广播，不算 bank conflict。
- 多个 Lane 写同一个 Shared Memory 位置：官方文档说明该地址由其中一个线程写入，具体哪个线程未定义；不能把 NutShellGPU 的“Lane 号最小者胜”泛化为 CUDA 的普遍保证。
- 不同地址落入同一 Bank：冲突，访问被拆分/串行化。

## 4. 手算例子（NutShellGPU 默认模型）

假设 32 Lane、32 Bank、每个 float 为 4 Byte，Shared 数组起始地址对齐，数组按 float 编址。

### 4.1 无冲突：shared[tid]

Lane l 访问 word 地址 l：

~~~text
bank(l) = l mod 32
~~~

32 个 Lane 分别访问 Bank 0–31，每个 Bank 一个不同地址，无冲突。

### 4.2 二路冲突：shared[2*tid]

Lane l 访问 word 地址 2l：

~~~text
bank(l) = (2*l) mod 32
~~~

- Lane 0 和 Lane 16 都访问 Bank 0，但地址分别为 word 0 和 word 32。
- Lane 1 和 Lane 17 都访问 Bank 2，但地址不同。
- 依此类推，每个被使用的 Bank 有两个不同地址请求。

因此是 2-way bank conflict，需要两个无冲突服务组。

### 4.3 Padding：shared[tid*33]

Lane l 访问 word 地址 33l：

~~~text
bank(l) = (33*l) mod 32 = l mod 32
~~~

每个 Lane 落在不同 Bank，可消除上述 stride=2 示例的冲突。矩阵转置中常见的 32×33 padding 就是类似思路；是否适用仍需结合真实二维索引推导。

### 4.4 同地址读取：shared[5]

所有 Lane 都读取同一个 word 地址 5：

~~~text
bank(l) = 5 mod 32 = 5
~~~

虽然所有 Lane 都访问 Bank 5，但地址完全相同，按读取广播规则处理，不是 32-way bank conflict。

## 5. 与 Global Memory Coalescing 的区别

| 对比 | Shared Bank Conflict | Global Memory Coalescing |
|---|---|---|
| 主要观察对象 | 多 Lane 请求映射到哪些 Bank | 多 Lane 地址覆盖哪些 sector/transaction |
| 常见问题 | 同一 Bank 的不同地址 | 地址分散到多个 sector/segment |
| 典型优化 | padding、改变 shared 数组布局/访问步长 | 改变线程到数据元素的映射、保证相邻 Lane 访问相邻地址 |
| 典型示例 | shared[2*tid] | global[2*tid] |

两者都与 Lane 地址有关，但不能互相替代。Global Coalescing 的详细笔记见 memory_coalescing.md。

## 6. 课堂讲义与 Gitee 规格的文字差异（必须保留）

03周.pdf PDF p.97 的文字写道：多个 Thread 在同一时钟周期读写同一个 Bank 的同一个内存地址会造成 bank conflict，并串行执行。

这与以下两份来源不一致：

- NutShellGPU 04 册 §2.2：同一 Bank 的不同地址冲突；多个 Lane 请求完全相同地址时采用广播/多播（读）或模型规定的同址写合并。
- NVIDIA CUDA Programming Guide 2.3.4.2：多个 Lane 读取同一个 Shared Memory location 时，word 会广播给请求线程；Bank Conflict 定义为同一 Bank 的不同元素请求。

因此，03周.pdf p.97 这句“同一个内存地址造成 bank conflict”至少对读取场景不准确，可能是课件文字简化或笔误。本文保留课件原文，不擅自改写为“老师原文就是不同地址”。

**答题建议：**

1. 若题目明确给出课件简化规则，先按题目给定模型作答。
2. 若题目问 CUDA Shared Memory 的真实 Bank Conflict 机制，应说明“同 Bank 不同地址冲突；同地址读取广播”。
3. 若题目没有说明是读还是写，不要把同址 Store 的 CUDA 数据竞争行为和同址 Load broadcast 混为一谈。
4. 03周.pdf p.98 另有“无 bank conflict / 二路 bank conflict”示意图；应结合题目地址映射计算，而不是只背 p.97 的文字。

## 7. 另一个容易混淆的概念：Register File Bank Conflict

03周.pdf pp.53–55 的 Operand Collector 部分讲的是寄存器文件 Bank 冲突，不是 Shared Memory Bank 冲突：

- 多个源寄存器映射到同一 Register File Bank，导致 Operand Collector 延迟收集操作数。
- Scoreboard 负责数据依赖/发射条件；Operand Collector 负责操作数读取与 Bank 仲裁。
- Shared Memory Bank 冲突发生在 Shared 地址空间的 LSU 访问，NutShellGPU 模型可能把未接受 Lane 放入 replay 子集。

考试时先确认题目说的是 RF bank、Shared bank，还是 Global coalescing。

## 8. 教师作业中的优化强调

GuidanceHW1Basic.md §4.7 把 Shared Memory Tiling 与 Coalesced Access 都列为 CNN Kernel 调优选项。它强调逐个优化、逐次测量，不应把 Shared Tiling 与 Bank Conflict 当成同一个优化。

这属于 HW1 作业优化指导，不是已确认的期末考试题目提示。

## 9. GENERATED 自测题（非教师原题）

1. 32 Lane 访问 shared[tid]，计算每 Lane 的 Bank，判断是否冲突。
2. 32 Lane 访问 shared[2*tid]，指出每个 Bank 有几个不同地址请求。
3. 32 Lane 读取 shared[7]，解释为什么不是 32-way bank conflict。
4. 若 Shared Bank 数改为 16、Bank 宽度仍为 4B，重新计算 shared[tid] 与 shared[2*tid] 的冲突情况。
5. 区分以下三种问题：寄存器文件 bank conflict、Shared Memory bank conflict、Global Memory coalescing。

## 10. 来源

- [03周.pdf，PDF pp.96–98：Shared Memory](Project Sources: 03周.pdf)
- [NutShellGPU 04 册 §2：Shared Memory bank 规则与 replay](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/04_存储系统微结构.md)
- [GuidanceHW1Basic.md §4.7](https://gitee.com/gpuap/nutshellgpu/blob/master/GuidanceHW1Basic.md)
- [NVIDIA CUDA Programming Guide 2.3.4.2](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/writing-cuda-kernels.html)
- [NVIDIA CUDA Best Practices Guide 10.2.3.1](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/)

