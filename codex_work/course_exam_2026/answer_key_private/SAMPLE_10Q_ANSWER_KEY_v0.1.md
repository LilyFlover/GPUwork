# GPU 期末样板题独立评分答案 v0.1

**私密评分文件 — 不得进入模型语料**

- Task ID：GPU-EXAM-KB-2026
- 日期：2026-12-05（Asia/Shanghai）
- 对应题集：questions/SAMPLE_10Q_v0.1.md
- 类型：GENERATED 练习题的独立参考答案，不是教师标准答案。
- **访问与索引规则：本文件只用于人工评分；严禁加入模型 RAG 语料、LM Studio 文档集合或任何模型上下文。**

## Q01 — GPU 数据路径与层次结构（10分）

**参考答案**

1. Host CPU 与离散 GPU 通常通过 PCIe 等 Host–Device 互连连接；GPU 芯片内部计算簇/SM 与 Memory Partition 之间通过片上网络 NoC 连接。两者不能混淆：PCIe 是 Host 到 Device，NoC 是 GPU 芯片内部。
2. CTA 被调度到 SM/SIMT Core 后，线程可使用 Register；同一 CTA 的线程可协作使用 Shared Memory；还可能访问 L1/Texture/Constant Cache 等缓存层次以及 Global Memory。具体缓存配置依架构而异。
3. L2 hit：请求的数据 sector/line 已在 L2，可由 L2 返回，不需要访问 DRAM。L2 miss：请求继续到 Memory Partition / DRAM Controller，访问 DRAM 后将数据返回，并可能回填 L2。
4. Bank 交错提供同一 Channel 内多个 Bank 的访问并行性；多个 Channel 提供多条数据通路，提升聚合带宽。Bank 与 Channel 的作用层次不同。

**评分点**
- 2分：区分 PCIe 与 NoC。
- 2分：正确说明 CTA/SM 与 Register/Shared/Cache/Global 的关系。
- 2分：正确说明 L2 hit 与 miss 的路径。
- 2分：区分 Bank interleaving 与 Channel bandwidth。
- 2分：说明参数/层次因架构而异，不把 NutShellGPU 参数泛化。

## Q02 — 4-lane SIMT 嵌套分支手算（10分）

**参考答案**

按题目约定，mask 最右位为 Lane 0：

| 路径 | mask | 活动 Lane | popcount |
|---|---|---|---:|
| B | 1110 | L1、L2、L3 | 3 |
| F | 0001 | L0 | 1 |
| C | 1000 | L3 | 1 |
| D | 0110 | L1、L2 | 2 |

- 外层：B 的活动 Lane 数 3，大于 F 的 1，因此先执行 B，后执行 F。
- 内层：D 的活动 Lane 数 2，大于 C 的 1，因此先执行 D，后执行 C。
- 内层 E 汇合 C/D 后活动掩码为 1000 OR 0110 = 1110。
- 外层 G 汇合 B/F 后活动掩码为 1110 OR 0001 = 1111。
- 概念路径次序：B 主体 → D → C → E（mask 1110）→ B 剩余部分 → F → G（mask 1111）。

E 只合并 B 路径内部的 C、D，外层 F 中的 L0 尚未执行，因此 E 处不是完整 Warp 的 1111。

**评分点**
- 3分：正确写出四个 Lane 集合和 popcount。
- 2分：正确判断内外层路径执行顺序。
- 2分：E 的 mask 为 1110。
- 2分：G 的 mask 为 1111。
- 1分：解释 E 不是全 Warp 汇合。

**边界：**题目仅给路径 mask 和 popcount 规则，不要求补写未给出的数值 PC 或具体机器指令。教师规格示例与课堂其他 SIMT 示例不可混为一题。

## Q03 — Warp 调度与 Scoreboard（10分）

**参考答案**

1. Scoreboard 追踪尚未完成的寄存器写入/依赖，避免指令在源操作数尚未就绪或相关依赖未解除时错误发射。Warp A 的 Load 尚未返回，R4 仍有未完成依赖，因此读取 R4 的下一条指令当前不能发射。
2. Warp B 的源数据已经准备好，问题不在数据依赖，而在 Operand Collector 访问寄存器文件时遇到 Bank 资源冲突，操作数收集/仲裁需要等待。
3. Warp C 的操作数与执行资源均就绪，因此可能成为当前可发射 Warp。实际选择仍受调度策略和当周期资源限制影响；题目未给完整周期状态，不指定唯一 issue cycle。
4. 当一个 Warp 因访存或依赖等待时，Scheduler 可以选择其他 ready Warp 发射独立指令，以利用执行流水并隐藏部分延迟。

**评分点**
- 3分：Scoreboard 与寄存器依赖/就绪性。
- 2分：识别 Warp A 的 Load RAW 等待。
- 2分：识别 Warp B 的 Operand Collector / RF Bank 结构资源冲突。
- 1分：识别 Warp C 当前更适合发射。
- 2分：说明多 Warp 延迟隐藏机制。

## Q04 — Global Memory Coalescing 计算（10分）

**参考答案**

- 每个 Warp 有 32 个 Lane，每个 Lane 请求 4B，总有效请求字节数为 32×4=128B。
- 模式 A：32 个 Lane 访问连续 float，覆盖连续 128B。按 32B 对齐 transaction 统计，需要 128/32=4 个 transaction。传输 128B，利用率 100%。
- 模式 B：Lane i 地址为 base+32i，每个 Lane 访问一个 4B word，32 个 Lane 分别落在 32 个不同的 32B segment。需要 32 个 transaction，总传输 32×32=1024B。
- 模式 B 利用率为 128/1024=12.5%。

**评分点**
- 2分：模式 A 为 4 transactions。
- 3分：模式 B 为 32 transactions。
- 2分：有效字节 128B、传输字节分别 128B/1024B。
- 2分：模式 B utilization=12.5%。
- 1分：说明离散访问导致过量传输。

**边界：**计算完全依据题设的 32-byte transaction、对齐和 4-byte word 假设。实际事务细节依 GPU 架构、访问大小和地址分布。

## Q05 — Shared Memory Bank Conflict 计算（10分）

**参考答案**

采用 bank = word_index mod 32：

- 情况 A：Row-major 的 `tile[32][32]` 中，`tile[i][0]` 的 word index 为 i×32。Bank=(i×32) mod32=0。所有 32 个 Lane 访问不同地址但落在同一 Bank，形成 32-way bank conflict。
- 情况 B：`tile[32][33]` 中，`tile[i][0]` 的 word index 为 i×33。Bank=(i×33) mod32=i mod32。32 个 Lane 分布到 32 个不同 Bank，按题设可并行服务。
- 情况 C：所有 Lane 读取完全相同的 Shared Memory 地址时，硬件可执行 Broadcast，不等同于不同地址映射到同一 Bank 的冲突。
- Bank Conflict 使请求拆成多个无冲突子请求/串行阶段，降低有效带宽和吞吐。

**评分点**
- 3分：情况 A 所有 Lane 落 Bank 0，32-way conflict。
- 3分：情况 B 映射到不同 Bank，padding 生效。
- 2分：相同地址 Broadcast 例外。
- 2分：说明冲突导致序列化和有效带宽下降。

## Q06 — CUDA 索引、Tiled MatMul 与同步（10分）

**参考答案**

1. `grid.x=ceil(29/16)=2`，`grid.y=ceil(35/16)=3`，总 CTA=2×3=6；每 CTA 16×16=256 threads。
2. `Row=blockIdx.y*16+threadIdx.y=2*16+5=37`；`Col=blockIdx.x*16+threadIdx.x=1*16+4=20`。Row=37 超出 M=35，Col=20 小于 N=29，因此该线程不负责有效输出，不应写 C[37,20]。
3. `ceil(17/16)=2` 轮。第二轮只覆盖 K=16 这一个有效元素，其余 15 个位置越界。
4. 每次加载 A/B Tile 时分别检查行、列、K 维边界；有效位置读取 Global Memory，越界位置写入 0 到 Shared Tile，避免非法访问并保持后续乘加正确。
5. __syncthreads() 是 CTA/Block 内屏障，参与该 CTA 的线程必须按规则到达。无效输出线程可能仍需参与 Tile 加载或屏障；若在屏障前提前 return，其他线程可能永远等不到所有参与者，造成未定义行为/死锁。可以让输出有效性条件控制最终计算/Store，但不能让部分线程跳过必要的 Block barrier。

**评分点**
- 2分：Grid=(2,3)，总 CTA=6。
- 2分：Row=37、Col=20，输出无效。
- 1分：K 方向两轮，第二轮 1 个有效 K 元素。
- 2分：输入越界填 0 / mask 处理。
- 3分：解释 Block barrier 的参与范围和禁止提前 return。

## Q07 — OpenCL / OpenACC / OpenMP / MPI 选择题（10分）

**参考答案**

| 场景 | 模型 | 基本单位 |
|---|---|---|
| A 跨设备显式 NDRange Kernel | OpenCL | Work-item / Work-group |
| B 编译器指令描述并行与数据传输 | OpenACC | Gang / Worker（按课程讲义抽象） |
| C 单机共享内存多线程 | OpenMP | Thread / Team |
| D 多节点 3D Stencil 消息交换 | MPI | Process / Rank |

- OpenMP：共享内存模型，多个线程可访问同一地址空间，通过 Team 内同步协作。
- MPI：分布式内存模型，各 Process 有自己的本地地址空间，通过 Send/Recv 和 Collective Communication 显式交换数据。
- Stencil 每个子域的边界计算依赖相邻子域的数据，因此要通过 Halo/Ghost Exchange 获取邻居边界值。
- 课程周07.pdf 中 Multi-GPU 的 OpenMP 示例是 Host Threads 管理多块 CUDA GPU；这与 OpenMP target offload 不是同一概念。

**评分点**
- 4分：A–D 模型匹配。
- 2分：基本并行单位。
- 2分：OpenMP 与 MPI 内存/通信差异。
- 2分：Halo/Ghost 作用。

## Q08 — Triton Fused Softmax（10分）

**参考答案**

1. 1000 的最小 2 的幂上界是 1024，因此每行 BLOCK_SIZE=1024。对列索引 1000–1023 设置 mask=false；load/store 时不得访问这些无效位置。
2. 按周08.pdf p.14，每个 Program Instance 处理一组行，并按 Program 数量 Strided 分配；具体每组行数依 Kernel 参数而定，题目未给出时不推算固定行数。
3. 数值稳定 Softmax：
   - m=max(x_i)；
   - e_i=exp(x_i-m)；
   - s=sum(e_i)；
   - y_i=e_i/s。
4. Fused kernel 可把 max、exp、sum、normalize 等步骤放在一个 Kernel/片上计算过程中，减少中间张量写回 Global Memory 再读入的流量。
5. 当行/Tile 能在片上存储与资源限制内处理时，融合通常更有利；若 Tile 过大导致寄存器/Shared Memory 压力、Occupancy 降低或编译器生成不理想，性能未必更好。Triton 教程也将其适用情形限定为行可放入 GPU SRAM 的矩阵类别。

**评分点**
- 2分：BLOCK_SIZE=1024、mask 范围正确。
- 2分：说明 Program Instance 的多行 Strided 分配。
- 2分：稳定 Softmax 四步。
- 2分：解释减少中间 Global Memory 往返。
- 2分：说明适用条件和性能边界。

## Q09 — TileLang / cuTile / Ascend C Tiling（10分）

**参考答案**

1. `@ct.kernel` 标记 Device Tile Kernel 入口；`ct.launch()` 由 Host 侧将 Kernel 排入 GPU 执行；`ct.load()` 从 Global Array 读取 Tile；`ct.store()` 将 Tile 结果写回 Array。
2. Array 位于 Global Memory、可变、具有物理/stride 布局；Tile 是 Kernel 内不可变的多维值，主要用于片上计算、矩阵运算、归约和形状变换。
3. Ascend C Host Tiling 根据输入 shape/资源等信息计算 Tile 参数，写入 Tiling 结构体；Device Kernel 读取结构体，按配置执行数据搬入 Local Memory、计算、同步和结果搬出。
3. TileLang 把 Tile 作为一等数据/计算抽象，官方文档示例用多级 Tiling 管理 Global / Shared / Fragment 等层次，并通过 Tile copy、GEMM 和软件流水组织数据移动与计算。课堂周08.pdf pp.105–106 只提供 TileLang 入口，细节属于官方文档补充。
4. Ascend C Host Tiling 根据输入 shape/资源等信息计算 Tile 参数，写入 Tiling 结构体；Device Kernel 读取结构体，按配置执行数据搬入 Local Memory、计算、同步和结果搬出。
5. 它们都采用 Tile/分块来管理数据和计算，但平台、运行时、内存空间、编译器和同步机制不同。概念可以比较，API 和硬件语义不可直接互换。

**评分点**
- 2分：cuTile 装饰器/launch/load/store 职责。
- 2分：Array 与 Tile 区别。
- 2分：TileLang Tile、多级内存、GEMM/流水的概念。
- 2分：Ascend C Host Tiling / Device Kernel 分工与结构体。
- 2分：跨平台比较并说明不可直接等同。

## Q10 — LLM GPU 编程与 FlashAttention（10分）

**参考答案**

1. QKᵀ 和 Softmax 输出 P 的形状为 N×N，若显式物化，其存储量随 N² 增长。
2. FlashAttention 将 Q/K/V 分块，使用片上 SRAM 暂存 Tile；按块计算 QKᵀ，并使用在线/分块 Softmax 累积归一化统计量和输出，减少反复写读完整中间注意力矩阵。
3. 算法不把完整 N×N attention matrix 写入 HBM；只保留必要的中间统计量/Tile，完成计算后写出 O。
4. 不是。精确 Attention 的主算术复杂度仍为 O(N²d) 量级；FlashAttention 的主要收益是减少 HBM IO 和 O(N²) 的额外中间矩阵存储，论文在其假设模型下给出更低的 HBM access 复杂度。
5. Triton Fused Attention 是一种实现/编程表达方式；Tile 编程提供表达分块计算、数据搬运和融合的抽象；FlashAttention 是利用 IO-aware tiling 的算法。算法、DSL 和硬件抽象不是同一个层次。

**评分点**
- 2分：识别 N×N 中间矩阵与 N² 存储。
- 3分：Tiling / SRAM / online Softmax / 避免物化。
- 2分：说明精确 Attention FLOPs 仍为 O(N²d)。
- 2分：说明 IO 与额外存储收益。
- 1分：区分算法、DSL 与编程抽象。

---

## 独立评分原则

- 本文件不作为模型语料。
- 对每道题记录：技术正确性、推理/计算、来源引用准确性。
- 如果模型答案与教师讲义/官方文档冲突，先记录冲突来源，不自动把模型答案视为正确。
- Q02 的 mask 规则只按题目给定条件评分；不扩展成对教师模拟器实现正确性的判断。
- 题集全部为 GENERATED，不能冒充教师标准答案。
