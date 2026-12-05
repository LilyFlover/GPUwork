# GPU 期末样板题集（10题）v0.1

- Task ID：GPU-EXAM-KB-2026
- 日期：2026-12-05（Asia/Shanghai）
- 类型：**GENERATED 自拟样板题，不是教师原题，不代表预测命题**
- 用途：检验知识覆盖、模型裸答能力、人工给页能力和 RAG 自动检索能力。
- 题目语料：本文件仅含题干、条件和来源标签；不包含标准答案。
- 评分答案：独立保存在 `answer_key_private/SAMPLE_10Q_ANSWER_KEY_v0.1.md`，严禁加入模型语料。

## 题目分布

| 题号 | 知识域 | 题型 | 来源标签 | 分值 |
|---|---|---|---|---:|
| Q01 | GPU 总体架构 / NoC / L2 / DRAM | 结构解释 | GENERATED | 10 |
| Q02 | 4-lane SIMT 分支分歧 | 手算追踪 | GENERATED（依据教师考试提示设计） | 10 |
| Q03 | Warp Scheduler / Scoreboard / Operand Collector | 机制分析 | GENERATED | 10 |
| Q04 | Global Memory Coalescing | 定量计算 | GENERATED | 10 |
| Q05 | Shared Memory Bank Conflict | 定量计算 | GENERATED | 10 |
| Q06 | CUDA Indexing / Tiled MatMul / Synchronization | 计算 + 代码推理 | GENERATED | 10 |
| Q07 | OpenCL / OpenACC / OpenMP / MPI | 对比与场景选择 | GENERATED | 10 |
| Q08 | Triton Fused Softmax | 算法与边界处理 | GENERATED | 10 |
| Q09 | TileLang / cuTile / Ascend C Tiling | 编程抽象比较 | GENERATED | 10 |
| Q10 | LLM GPU Programming / FlashAttention | 算法与 IO 分析 | GENERATED（论文补充） | 10 |

---

## Q01 — GPU 数据路径与层次结构（10分）

请从 CPU Host 发起一次 GPU Kernel 的角度，说明数据和执行控制经过的主要层次：

1. Host 与离散 GPU 之间通常由什么互连连接？GPU 芯片内部的计算簇与 Memory Partition 又通过什么互连通信？
2. 一个 CTA/Thread Block 被分派到 SM/SIMT Core 后，线程可能使用哪些片上存储层次？
3. 当一次 Global Memory 访问命中 L2 与未命中 L2 时，后续数据路径有何区别？
4. DRAM 中多个 Bank 和多个 Channel 分别提供什么类型的并行性？

**来源：**02周-2026秋.pdf pp.5–6；03周.pdf pp.8–9、34–37、94–103；周05.pdf pp.24–30。教师架构补充：NutShellGPU 00/04 册。  
**注意：**若使用 NutShellGPU 的具体参数，必须注明它们是该教学模型的参数，不能泛化为所有 GPU。

## Q02 — 4-lane SIMT 嵌套分支手算（10分）

一个 Warp 只有 Lane 0–3，初始活动掩码为 `1111`。按本题约定，掩码最右边的 bit 对应 Lane 0。

控制流路径如下：

- 外层分支将 Warp 分成路径 B（mask=`1110`）和路径 F（mask=`0001`），两条路径在 G 汇合。
- B 路径内部再分成路径 C（mask=`1000`）和路径 D（mask=`0110`），两条路径在 E 汇合。
- 采用题目给定的路径优先规则：分歧后优先执行活动 Lane 数量较多的子路径；数量相同时按题目另行给定的规则处理。本题不涉及相同数量的情况。

回答：

1. 分别写出 B、F、C、D 的活动 Lane 集合和 popcount。
2. 写出内层 E 汇合时的活动掩码，以及外层 G 汇合时的活动掩码。
3. 给出 B/F 两条外层路径与 C/D 两条内层路径的执行先后顺序。
4. 解释为什么 E 处不能直接认为整个 Warp 的 4 个 Lane 都已汇合。

**来源：**03周.pdf pp.46–48；9-10周.pdf pp.20–25；周05.pdf pp.4–10；NutShellGPU 03 册 §4.7。  
**考试相关性说明：**教师 NutShellGPUbackend 的 GuidanceHW2Basic.md §4.1 明确提到期末 4-lane 手算题同构；本题是据此设计的 GENERATED 练习，不是教师原题。

## Q03 — Warp 调度与 Scoreboard（10分）

某 SIMT Core 同时驻留 Warp A、B、C。某一时刻：

- Warp A 的下一条指令读取寄存器 R4，而此前发出的 Load 尚未返回，Scoreboard 仍记录该依赖未完成。
- Warp B 的源寄存器值已经就绪，但其 Operand Collector 请求遇到寄存器文件 Bank 资源冲突。
- Warp C 的下一条 ALU 指令操作数全部就绪，也没有已知结构冲突。

回答：

1. Scoreboard 主要解决什么问题？为什么 Warp A 当前不适合发射这条指令？
2. Warp B 的问题与 Warp A 的问题有什么不同？
3. Warp C 为什么可能被优先发射？
4. 多个 Warp 之间切换执行如何帮助隐藏长延迟？

**来源：**03周.pdf pp.39–55；9-10周.pdf pp.66–75、91–117、141–145；NutShellGPU 03 册 §§5–8。  
**注意：**题目未给出完整周期参数，不要求推算精确 issue cycle。

## Q04 — Global Memory Coalescing 计算（10分）

假设：

- 一个 Warp 有 32 个 Lane；
- 每个 Lane 读取一个 4-byte `float`；
- 内存访问按对齐的 32-byte transaction 统计；
- 不考虑 Cache 命中、额外预取或其他 Warp 的访问。

比较两个访问模式：

- 模式 A：Lane i 读取 `A[i]`，数组首地址 32-byte 对齐。
- 模式 B：Lane i 读取 `A[8*i]`，数组首地址 32-byte 对齐。

回答：

1. 模式 A 需要多少个 32-byte transactions？
2. 模式 B 需要多少个 32-byte transactions？
3. 两种模式各自请求的有效字节数是多少？实际传输字节数是多少？
4. 模式 B 的 transaction utilization 是多少？为什么它更低？

**来源：**周05.pdf pp.32–40；NVIDIA CUDA C++ Best Practices Guide §10.2.1（访问事务大小依赖架构；本题明确给出 32-byte 条件）。

## Q05 — Shared Memory Bank Conflict 计算（10分）

假设一个 Shared Memory 有 32 个 Bank，每个 Bank 每周期可服务一个 32-bit word；连续的 32-bit word 按 Bank 0、1、…、31 循环映射。一个 Warp 的 Lane i 执行同一条指令：

- 情况 A：读取二维数组 `tile[32][32]` 的 `tile[i][0]`，数组按 Row-major 连续存储。
- 情况 B：将数组声明为 `tile[32][33]`，仍读取 `tile[i][0]`。
- 情况 C：所有 Lane 读取同一个 Shared Memory 地址。

回答：

1. 情况 A 中每个 Lane 映射到哪个 Bank？会出现什么冲突？
2. 情况 B 中每个 Lane 映射到哪个 Bank？为什么 padding 有效？
3. 情况 C 是否一定产生与 A 相同的 Bank Conflict？解释 Broadcast 的例外。
4. 说明 Bank Conflict 对有效带宽的影响。

**来源：**03周.pdf pp.96–98；NVIDIA CUDA C++ Best Practices Guide §10.2.3.1。  
**注意：**本题明确给出 32-bank/32-bit 映射模型，按题设计算。

## Q06 — CUDA 索引、Tiled MatMul 与同步（10分）

实现矩阵乘法 C=A×B：

- A 的尺寸为 M×K = 35×17；
- B 的尺寸为 K×N = 17×29；
- 输出 C 的尺寸为 M×N = 35×29；
- 每个 CTA 计算 16×16 的输出 Tile；
- 每轮 K 方向处理 16 个元素，即 BM=BN=BK=16；
- Block 使用 16×16 个线程，每个线程负责一个输出元素。

回答：

1. Grid 的 x、y 方向分别需要多少个 CTA？总 CTA 数是多少？
2. 对于 `blockIdx=(x=1,y=2)`、`threadIdx=(x=4,y=5)`，计算 Row、Col，并判断该线程是否负责有效输出。
3. K 方向需要循环几轮？最后一轮有多少个有效 K 元素？
4. 对于越界的 A/B Tile 元素，应如何处理？
5. 为什么不能让所有输出越界线程在第一个 `__syncthreads()` 之前直接 `return`？

**来源：**04周.pdf pp.24–28、48–52、107、114–133；周05.pdf pp.68–73、79–88。

## Q07 — OpenCL / OpenACC / OpenMP / MPI 选择题（10分）

针对以下四种需求，选择最合适的并行模型，并说明理由：

A. 希望同一份 Kernel 能面向不同厂商的 CPU/GPU/DSP 等设备，显式组织 NDRange 与 Work-item。  
B. 已有 C/C++ 循环，希望通过编译器指令描述并行区域和数据传输，让编译器负责更多映射细节。  
C. 在单台多核 CPU 上使用共享内存多线程并行循环。  
D. 在多台计算节点上划分 3D Stencil 子域，通过消息交换相邻边界 Halo/Ghost 数据。

回答：

1. A–D 分别对应什么模型？
2. 写出每种模型的基本并行单位。
3. 说明 OpenMP 与 MPI 的内存/通信模型差异。
4. 为什么 MPI Stencil 需要 Halo/Ghost Exchange？

**来源：**周07.pdf：OpenCL pp.4–33；OpenACC pp.35–57；OpenMP pp.60–70；MPI pp.103–130、147；MPI+CUDA pp.131–146。

## Q08 — Triton Fused Softmax（10分）

某矩阵每一行有 1000 个有效元素。按课程 Softmax 示例，使用一个 Triton Program Instance 处理一行，Block 中元素数必须为 2 的幂。

回答：

1. 选择多大的 BLOCK_SIZE？需要对哪些索引施加 mask？
2. 写出数值稳定 Softmax 的计算步骤。
3. Fused Softmax 为什么可能减少 Global Memory 流量？
4. 这种融合在什么条件下更有利？为什么不能据此断言所有形状都一定更快？

**来源：**周08.pdf pp.12–21；Triton 官方 Fused Softmax Tutorial。

## Q09 — TileLang / cuTile / Ascend C Tiling（10分）

回答以下问题：

1. cuTile Python 中，`@ct.kernel`、`ct.launch()`、`ct.load()` 和 `ct.store()` 分别承担什么职责？
2. cuTile 的 Array 与 Tile 在存储位置、可变性和用途上有什么区别？
3. TileLang 的 Tile 抽象如何与多级内存、数据搬运、GEMM 和软件流水配合？
4. Ascend C 中 Host 侧 Tiling 与 Device 侧 Kernel 如何分工？Tiling 参数如何传递？
5. TileLang/cuTile 与 Ascend C 都涉及分块计算，但为什么不能把它们的 API 和硬件语义直接等同？

**来源：**周08.pdf pp.104–116；NVIDIA cuTile Python 官方文档；TileLang 官方 Overview/Programming Guides；华为 Ascend C 算子开发指南（外部补充，非教师讲义）。

## Q10 — LLM GPU 编程与 FlashAttention（10分）

对序列长度为 N、Head Dimension 为 d 的精确 Attention：

~~~text
S = Q K^T / sqrt(d)
P = softmax(S)
O = P V
~~~

回答：

1. 朴素实现中的中间注意力矩阵 S/P 的形状和存储规模如何随 N 变化？
2. FlashAttention 如何利用 Tiling、片上 SRAM 和在线 Softmax 减少 HBM 访问？
3. 为什么 FlashAttention 可以避免物化完整 N×N 注意力矩阵？
4. FlashAttention 是否把精确 Attention 的主计算复杂度从 O(N²d) 降为 O(Nd)？说明理由。
5. 它与 Triton Fused Attention / Tile 编程有什么关系？

**来源：**周08.pdf pp.44–51；Dao et al., FlashAttention, NeurIPS 2022（外部研究补充，非教师第13–14周原版讲义）。

---

## 使用规则

- 本题集全部标记为 GENERATED；不能写成“教师原题”或“期末预测题”。
- 题目来源用于追溯知识依据，不代表教师承诺会考。
- 本文件可以进入模型练习语料；独立答案文件不得进入。
- 正式测试时，三种模式使用完全相同的题干：
  1. Bare：不给资料；
  2. Manual-page：人工给出正确课件页；
  3. Auto-RAG：只给题目，由本地检索系统找资料。
