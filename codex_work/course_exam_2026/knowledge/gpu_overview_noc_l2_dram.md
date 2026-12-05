# GPU 总体架构、NoC、L2 与 DRAM

- 版本：v0.1
- 日期：2026-12-05（Asia/Shanghai）
- 类型：课程知识笔记（课堂讲义 + NutShellGPU 教师架构规格）
- 考试相关性：高（02周-2026秋.pdf 将 GPU 总体架构、NoC、L2 和访存系统列入第 3–6 周范围；但当前未发现教师明确说这些细节是期末必考）
- 课堂来源：02周-2026秋.pdf pp.5–6；03周.pdf pp.8–9、34–37、94–103；周05.pdf pp.24–30。
- 教师架构来源：NutShellGPU_spec/00_总览与配置参数.md §§2–6；NutShellGPU_spec/04_存储系统微结构.md §§1、4、7–9、11–14。
- 重要边界：NutShellGPU 是教学用的可配置 GPU 基线模型。其 00 册明确定位为基于公开资料、总体对标 Fermi/Kepler 时代的教科书基线，不包含图形管线。本文中的 GPC/NSM 数量、crossbar、L2/DRAM 参数和时序均是 NutShellGPU 模型值，不是当前所有 NVIDIA GPU 的通用规格。

## 1. 课堂范围与证据边界

### 1.1 课程大纲

02周-2026秋.pdf pp.5–6 将第 3–6 周列为 GPU 架构，明确包含 GPU 架构综述、SIMT 核、片上网络 NoC、L2 和访存系统。因此 NoC/L2/DRAM 属于课程范围。

### 1.2 课堂 PPT 实际展开程度

- **03周.pdf p.9**：GPGPU-Sim 总体架构图，把 GPU 表示为多个 SIMT Cluster、SIMT Core、Interconnection Network、访存单元和片外 DRAM。
- **03周.pdf pp.34–37**：展示 SIMT Core 前端、缓存子系统、SMem/L1 D$/Texture/Constant Cache、片上网络，以及通过交错执行 Warp 隐藏延迟的思路。
- **03周.pdf pp.94–100**：列出存储单元类型，并分别介绍 Register File、Shared Memory、L1 Cache、Constant Cache。
- **03周.pdf pp.102–103**：CTA 调度及资源允许时将 CTA 分派到 SIMT Core 的过程。
- **周05.pdf pp.24–30**：DRAM Core Array、DRAM Bursting、多 Bank、Banking 与 GPU 片外存储系统；p.30 用 RTX6000/GDDR6 举例说明多个 memory channels 如何提供聚合带宽。

**当前可见课堂 PPT 没有把 NoC 的 flit/virtual channel/仲裁、L2 slice 的组相联参数、FR-FCFS 队列算法完整展开。**这些细节以下来自教师 Gitee 的 NutShellGPU 架构规格，不应标记成课堂 PPT 已逐项讲过的内容。

## 2. 从 Host 到 DRAM 的系统级路径

NutShellGPU 00 册 §2 的系统视图可概括为：

~~~text
Host CPU / System DDR
        |
      PCIe
        |
Command Processor / CTA Work Distributor
        |
  4 GPC / 16 NSM
        |
      NoC XBAR
        |
  6 Memory Partitions (MP)
  ├─ L2 slices
  ├─ FB memory scheduler
  ├─ ROP atomic unit
  └─ GDDR5 channel interface
        |
  6 GDDR5 channels
        |
   DRAM banks / rows
~~~

层级命名对照（NutShellGPU 00 册 §2）：

| 教材术语 | NutShellGPU | NVIDIA 对照术语 |
|---|---|---|
| SIMT core | NSM | SM |
| SIMT core cluster | GPC | GPC |
| thread block | CTA | thread block |
| memory partition | MP | memory partition / FB |
| memory access scheduler | FB scheduler | memory controller |

不要混淆 **PCIe** 和 **NoC**：
- PCIe 连接主机 CPU 与离散 GPU，承载 host-device 数据拷贝和命令/完成通知。
- NoC 是 GPU 芯片内部 NSM 与 Memory Partition 之间的互连。

## 3. NutShellGPU 基线参数总览

| 层级/资源 | NutShellGPU 规格 |
|---|---|
| GPC / NSM | 4 GPC；每 GPC 4 NSM；全片 16 NSM |
| Warp | 32 lanes |
| 每 NSM 默认 Shared + L1D SRAM | 64 KiB，默认 48 KiB Shared + 16 KiB L1D |
| L1 Instruction Cache | 8 KiB，4-way，128B line |
| L1 Constant Cache | 8 KiB |
| Memory Partition | 6 |
| 每 MP 的 L2 | 2 × 128 KiB slice |
| 全片 L2 | 6 × 2 × 128 KiB = 1536 KiB = 1.5 MiB |
| 片外内存 | 6 个 GDDR5 channel；每通道 32-bit、8 banks、1 GiB |
| 聚合片外带宽 | 120 GB/s（规格按 5.0 GT/s/pin × 32-bit × 6 核算） |
| MP 地址交织 | 256B 粒度，XOR 折叠到 6 个 MP |

这些数值是 NutShellGPU 规格参数，不是课堂题目未给条件时可以默认套用的所有 GPU 通用常数。

## 4. NoC：芯片内部互连

来源：NutShellGPU 00 册 §4.3、04 册 §8。

### 4.1 拓扑和端口

- 基线拓扑为全交叉开关（crossbar）。
- 16 个 NSM 端口 + 6 个 MP 端口。
- 每个端口每周期可收发各 1 个 flit。
- 不是 Mesh/环形 NoC；题目若采用其他拓扑，应按题目重新分析。

### 4.2 Flit、Packet 与虚通道

- 一个 flit 的负载为 8 Byte。
- Packet 由 1 个 header flit 和若干 data flit 组成。
- 读请求/原子请求：1 个 header。
- 32B 写请求：1 个 header + 4 个 data flits。
- 读响应：1 个 header + 4 个 sector data flits。
- 2 条 Virtual Channels：
  - REQ：每输入端口 4 flit buffer；
  - RSP：每输入端口 4 flit buffer。
- 响应通道与请求通道分离，避免响应被请求队头阻塞。

### 4.3 仲裁与时序

- 输入/输出端均使用 Round-Robin 仲裁。
- 仿真模型用贪心方式求不冲突的输入—输出匹配。
- 路由器流水：1 cycle。
- 链路：1 cycle/flit。
- 缓冲满时发送方等待或 replay，记录 NoC backpressure。
- 功能模拟器可将 NoC 简化为 send(pkt)，直接调用 MP 逻辑；这不代表周期模拟器没有 NoC 延迟。

**理解重点：**NoC 的作用是把来自不同 NSM 的访存请求送到相应 MP，并把响应送回源 NSM。请求/响应分离、仲裁和 backpressure 共同决定互连是否成为瓶颈。

## 5. Memory Partition 与 L2

来源：NutShellGPU 00 册 §4.4、04 册 §§7、9。

### 5.1 一个 MP 包含什么

每个 MP 包含两个 L2 slices、一个 FB memory scheduler、一个 ROP atomic unit 和一个 GDDR5 channel interface。因此，Memory Partition 不只是一个 L2 cache bank；它还连接片外 DRAM 调度和原子操作处理。

### 5.2 L2 slice 参数

NutShellGPU 每个 L2 slice：
- 容量：128 KiB；
- 8-way set associative；
- 128B cache line；
- 每条 line 分成 4 个 32B sectors；
- 128 sets；
- LRU replacement；
- 每 slice 64 MSHR；
- 同一 slice 的入站请求按到达顺序处理（规格中的顺序模型）。

全片共 12 个 slices，总容量 1.5 MiB。

### 5.3 L2 的读写路径

- L2 read hit：返回请求所需 sector。
- L2 read miss：请求进入 FB scheduler，访问 DRAM；数据返回后回填对应 slice，再返回 NSM。
- 同一 line 的并发 miss 可由 MSHR 合并。
- Global store 在该模型中采用 write-through；完整覆盖 sector 的写缺失可以不读旧 DRAM sector，部分覆盖写缺失则需要 RFO（Read For Ownership）后合并。
- 原子操作命中/回填后交给 ROP；同一 MP 同一 line 的原子严格串行。

### 5.4 地址如何选 MP 和 slice

NutShellGPU 04 册 §7.1 给出模型专用 XOR hash。设 global 物理字节地址为 A：

~~~text
b256  = A[31:8]
fold  = b256[5:0] ^ b256[11:6] ^ b256[17:12] ^ b256[23:18]
mp    = fold % 6
slice = (A[7] ^ A[14] ^ b256[3]) & 1
~~~

这里 256B block 号经 XOR 折叠后映射到 6 个 MP；再由地址位选择 MP 内两个 L2 slices。它是 NutShellGPU 的散列方案，不是所有 GPU 都采用的地址映射公式。

## 6. DRAM：Channel、Bank、Row 与调度

来源：周05.pdf pp.24–30；NutShellGPU 04 册 §§7.2、11、12。

### 6.1 DRAM 组织与并行性

- DRAM Core Array 访问较慢。
- Burst 把同一行中的一组数据先装入内部 buffer，再以接口速率分多次传输。
- 多个 Bank 可以交错安排访问，减少单 Bank burst 期间接口空闲。
- 多个 Channel 提供更宽的总数据通路，提升聚合带宽。

周05.pdf p.30 用 NVIDIA RTX6000/GDDR6 举例：一个 32-bit GDDR6 接口约提供 56 GB/s，整体目标带宽 672 GB/s，因此示例 GPU 使用 12 个 memory channels。**这是课件中的 RTX6000 示例，不要与 NutShellGPU 的 6-channel GDDR5 参数混为一谈。**

### 6.2 NutShellGPU GDDR5 参数

- 6 channels；
- 每 channel 32-bit；
- 每 channel 8 banks；
- 每 channel 容量 1 GiB；
- 32B burst atom；
- 每 channel 理论峰值 20 GB/s，全片 120 GB/s。

### 6.3 FB Scheduler：FR-FCFS

NutShellGPU 04 册 §11 使用 FR-FCFS（First-Ready, First-Come First-Serve）：

1. 若存在当前 ACTIVE row 的待服务请求，优先行命中（先读后写）。
2. 没有可服务行命中时，服务最老的读请求；必要时先 PRE 旧行，再 ACTIVATE 新行，最后发 CAS。
3. 写请求通常等读队列空，或读请求累计达到 write_drain_threshold=32 后再排空。
4. 写后同一 Bank 再读还需满足 tWR + tRP。

直觉：优先利用已经打开的 row，减少 PRE/ACTIVATE 开销；同时通过写排空阈值避免写请求无限期等待。

### 6.4 行命中与行未命中

NutShellGPU 04 册 §12 给出：

| 参数 | 模型值 | 含义 |
|---|---:|---|
| tCAS | 12 ns | 列读到数据出 |
| tRCD | 12 ns | ACTIVE 到读/写 |
| tRP | 12 ns | PRECHARGE |
| tRAS | 28 ns | ACTIVE 后最短保持时间 |
| tRC | 40 ns | 同 Bank 的 ACTIVE-to-ACTIVE 间隔 |
| tWR | 12 ns | 写恢复 |
| tBURST | 1.6 ns | 32B atom 占数据总线时间 |

- Row hit：通常只需 tCAS + tBURST。
- Row miss：需要 precharge/activate 等额外开销；04 册 §12 的命令级描述为在 row-hit 路径上增加 tRP + tRCD。00 册 §5 的 CycleSim 名义延迟表将 row hit 记为 400 cycles、row miss 记为 400 + tRP + tRCD ≈ 424 cycles（不含排队）。
- 所有 Bank 共用 Channel 数据总线；不同 Bank 的 burst 不能同时占用同一条数据总线。

## 7. 存储层次与一致性边界

综合 03周.pdf pp.94–100、04周.pdf pp.82–86 与 NutShellGPU 00 册 §§3、6：

| 存储层次 | 主要可见范围 | NutShellGPU 中的位置/作用 |
|---|---|---|
| Register File | 单线程寄存器状态 | NSM 内，Operand Collector 访问 |
| Shared Memory | CTA 内线程共享 | NSM 内 SRAM，软件显式管理 |
| L1D | NSM 局部 | 每 NSM 的缓存分区，默认 16 KiB |
| L1 I-Cache | 指令取址 | 每 NSM 8 KiB |
| Constant Cache | 只读常量 | 每 NSM 8 KiB，Warp 同址广播 |
| L2 | 全片共享一致点 | 每 MP 两个 slice |
| Global Memory / DRAM | 全 grid、跨 kernel、host 分配 | 6 个 GDDR5 channels |
| Local Memory | 单线程私有 spill/stack | 物理上在 DRAM，经 L1/L2 |

一致性模型（NutShellGPU 基线）：
- L1D 不跨 NSM 维护缓存一致性。
- L2 是全局共享的一致点。
- 跨 CTA 可写共享数据必须正确使用 global memory、atomic 和 memory fence；不能假设不同 CTA 锁步或自动拥有 grid barrier。
- MEMBAR、BAR.SYNC 和 atomic 的分工见 cuda_indexing_sync_tiled_patterns.md。

## 8. 名义延迟：只适用于 NutShellGPU 时序模型

00 册 §5 在 1 GHz 配置下给出名义值（不含排队竞争）：

| 路径 | 名义延迟 |
|---|---:|
| L1D hit | 30 cycles |
| L2 hit（含 NoC 往返） | 180 cycles |
| DRAM row hit（经 L2/NoC） | 400 cycles |
| DRAM row miss | 约 424 cycles |

这些是 CycleSim 配置的参考参数，不是对实际 NVIDIA GPU 的实测延迟，也不代表固定的真实硬件延迟。

## 9. 常见易错点

1. PCIe 是 Host↔GPU 互连；NoC 是 GPU 芯片内部 NSM↔MP 互连。
2. NSM/SM、GPC、MP、L2 slice、DRAM channel 是不同层级，不能互相替换。
3. 一个 MP 同时包含 L2 slice、FB scheduler、ROP 和 DRAM channel interface。
4. L2 slice 与 DRAM channel 不是同一个概念；每个 MP 在本模型中有两个 L2 slices、一个 GDDR5 channel。
5. Channel 提供通道级带宽；Bank/Row 用于隐藏 DRAM 内部访问延迟；多个 Bank 共享 Channel 总线。
6. FR-FCFS 不是简单 FIFO：行命中优先，同时保留最老请求策略。
7. 课件 RTX6000/GDDR6 的 12 channels 与 NutShellGPU GDDR5 的 6 channels 属于不同示例。
8. 00/04 册中的具体拓扑、缓存容量、地址 hash 和周期参数属于 NutShellGPU，不应泛化成所有 NVIDIA GPU 的硬件常数。

## 10. 考试答题框架（GENERATED 提示，非教师原题）

遇到 GPU 存储系统架构题，可按以下顺序组织：
1. 先画 Host/PCIe/GPU/NoC/MP/DRAM 的层次图。
2. 标出 SM/NSM 与 GPC 的计算层级。
3. 说明 Global 请求从 L1 到 NoC、L2、FB scheduler、DRAM 的路径。
4. 区分 L2 hit、DRAM row hit、row miss。
5. 解释 Channel/Bank/Row 与 FR-FCFS 如何影响吞吐。
6. 最后说明 L1/L2 一致性和跨 CTA 同步边界。

## 11. 来源

### 课堂讲义

- 02周-2026秋.pdf pp.5–6：第 3–6 周 GPU 架构内容。
- 03周.pdf pp.8–9：从 CUDA 到 GPU 的总体架构；GPGPU-Sim 的 SIMT Cluster/NoC/DRAM 示意。
- 03周.pdf pp.34–37：SIMT Core、缓存子系统、NoC 与细粒度多线程。
- 03周.pdf pp.94–100：存储类型、Register File、Shared Memory、L1、Constant Cache。
- 03周.pdf pp.102–103：CTA 调度。
- 周05.pdf pp.24–30：DRAM Core Array、Burst、Banking、Off-chip memory subsystem。

### 教师 Gitee 架构规格

- [NutShellGPU 00 册：总览与配置参数](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/00_总览与配置参数.md)。
- [NutShellGPU 04 册：存储系统微结构](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/04_存储系统微结构.md)。
- [NutShellGPU README](https://gitee.com/gpuap/nutshellgpu/blob/master/README.md)：说明其为教学级 GPU 硬件/周期模拟器，架构规格书为权威定义。
