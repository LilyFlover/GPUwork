# Warp Scheduler、Scoreboard 与 Operand Collector

- 版本：v0.1
- 日期：2026-12-05（Asia/Shanghai）
- 类型：课程知识笔记（课堂 PPT + NutShellGPU 教师规格/RTL）
- 考试相关性：高（课程直接讲授并与大纲中的 GPU 微架构/流水线知识对应；尚未发现教师明确写“期末必考”的单独题目提示）
- 课堂来源：03周.pdf PDF pp.39–44、49–50、53–55；9-10周.pdf PDF pp.4–6、66–75、91–104、106–117、141–145、163。
- 教师架构来源：NutShellGPU_spec/03_NSM_SIMT核心微结构.md §§5–8。
- RTL 来源：NutShellGPU_hw/rtl/scoreboard.sv、operand_collector.sv、nsm.sv。
- 重要边界：Round-Robin、64 Warp slots、4 scoreboard entries、4 RF banks、8 collector units 等数值属于 NutShellGPU 教学模型或特定课件模型，不应泛化为所有 NVIDIA GPU 的固定参数。

## 1. 先把四个部件分清楚

| 部件 | 主要问题 | 典型输入/状态 | 解决的阻塞 |
|---|---|---|---|
| Warp Scheduler | 下一条让哪个 Warp 发射？ | Warp 是否 ready、I-Buffer 是否有指令、依赖位、执行部件是否空闲 | 选择可发射 Warp |
| Scoreboard | 这条指令的数据依赖是否已经解除？ | 未完成目的寄存器、depvec | RAW/WAW/WAR 等数据冒险 |
| Operand Collector | 指令所需的源寄存器操作数是否收集齐？ | Collector Unit、RF Bank 请求、ready 位 | RF Bank 读取仲裁与操作数收集延迟 |
| Instruction Replay | 指令遇到结构/资源冲突时怎样恢复？ | replay 状态、未接受的访存子请求 | LSU/内存侧资源冲突，不必把整个 GPU pipeline 全局停住 |

不要把 Scoreboard、Operand Collector 和 Instruction Replay 当成同一个“等待机制”。

## 2. Warp Scheduling

### 2.1 课堂内容

- 03周.pdf pp.39–44：SIMT 核取址、译码、I-Buffer、发射；p.43 讲 Round-Robin Priority，p.44 讲发射后的操作。
- 9-10周.pdf pp.66–75：理想内存系统下的 Warp 调度、细粒度多线程、Round-Robin 轮询、用其他 Warp 的执行隐藏内存等待。
- 9-10周.pdf pp.56–60：收敛屏障与 spin-lock 的学术调度机制示例；这是扩展背景，不等同于普通 Round-Robin 基线。

### 2.2 NutShellGPU 规格

来源：03 册 §5。

一个 Warp 在某周期可发射，需同时满足：

1. Warp valid、未退出、未处于 barrier wait。
2. I-Buffer 头部已有有效指令。
3. 该指令 depvec 为 0。
4. 没有被 LSU replay 状态扣留。
5. 目标执行部件有空位。

基线调度策略：

- 每个 NSM 一个 issue Round-Robin 游标。
- 从游标开始按 Warp slot 递增扫描，选择第一个合格 Warp，发射一条指令。
- 发射后游标移动到该 Warp 的下一个 slot。
- 没有合格 Warp 时，该周期不发射，记录 stall_cycle。
- 该基线不实现 GTO/ICOUNT 等扩展调度策略。

NutShellGPU 的模型值包括 64 个 Warp slots、每周期最多发射一条 Warp 指令，以及具体执行部件容量；题目没有指定 NutShellGPU 时不要直接套这些数字。

### 2.3 关键理解

Round-Robin 的优点是简单、公平；在足够多 Warp 的情况下，可以在一个 Warp 等待长延迟访存时调度其他 Warp，让执行单元保持忙碌。

隐藏延迟的基本条件是：
- 一个核心上有足够多可运行 Warp；
- Warp 可以细粒度切换；
- 每个 Warp 的寄存器状态独立保存，切换不必在寄存器和内存之间反复搬运。

## 3. Scoreboard（记分牌）

### 3.1 课堂内容

- 03周.pdf pp.49–50：Scoreboard 是集中控制部件，跟踪寄存器/处理部件的数据装载与完成状态；防止 RAW、WAR、WAW 数据冒险；V100 的 Scoreboard 位于发射阶段并与 Warp Scheduler、SIMT Stack 协作。
- 9-10周.pdf pp.91–104：从传统按寄存器逐项标记的 Scoreboard，过渡到 Two-Loop Approximation 中的 Coon 式短表项/依赖位向量。

### 3.2 NutShellGPU 规格：Coon 式顺序记分牌

来源：03 册 §6。

- 每 Warp 只有 4 个 Scoreboard entries。
- 每项记录目的寄存器的类别/编号和 valid。
- 指令进入 I-Buffer 时，取出该指令所有源、目的操作数（包括谓词守卫等适用寄存器），与该 Warp 的 4 项比较，生成 4-bit depvec。
- 只要 depvec 非零，指令就不能发射；depvec 为 0 才具备依赖层面的发射资格。
- 指令发射时，为目的寄存器分配一个空闲项。
- 指令写回时释放对应项，并清除该 Warp I-Buffer 中相关 depvec 位。

该模型使用短表项跟踪“尚未完成的目的寄存器”，而不是给每个物理寄存器分配一个全局忙闲位。4 项是 NutShellGPU 参数，不是所有 GPU 的固定值。

### 3.3 为什么按序发射也很重要

在 NutShellGPU 规格中，同一 Warp 的指令按程序序经过 Issue、Operand Collector、Execute、Writeback。这个顺序约束配合 Scoreboard，使简单结构能够处理 RAW/WAW/WAR 风险；若改变执行/写回次序，必须重新分析是否仍然安全。

## 4. Operand Collector（操作数收集器）

### 4.1 课堂内容

- 03周.pdf pp.53–55：Operand Collector、Register File Bank、单 Bank 每周期访问限制、Collector Unit 和 Bank 冲突时序示意。
- 9-10周.pdf pp.106–117：Three-Loop Approximation 的寄存器文件面积/端口成本、Banked Register File、Operand Collector 形成第三个调度循环。
- 9-10周.pdf pp.141–145：Arbitrator、单端口 RF banks、Crossbar、Collector Units 和完整操作数送入 SIMD 执行单元的流程。
- 9-10周.pdf p.163：Operand Collector timing 示例。

### 4.2 NutShellGPU 规格

来源：03 册 §§7–8。

- RF 物理组织：4 个单端口逻辑 Bank；每 Bank 每周期接受一次访问（读或写）。
- Bank 映射：bank(w, regnum) = (regnum + warp_slot) mod 4。
- 64-bit 操作数占两个相邻 Bank。
- Operand Collector 共 8 个 Unit；每个保存 Warp、PC、exec_mask、opcode、目标和最多 4 个操作数的 ready 状态。
- 每周期先服务写回；写回占用其目的 Bank 且优先级最高。
- 剩余最多 3 个 Bank 访问名额给未就绪源操作数；按 collector 年龄、Warp slot、操作数序号排序并仲裁。
- 一个 collector 的全部操作数 ready 后，还需确认执行部件空闲，并遵守同一 Warp 的程序序，再进入 Execute。
- 同一条指令的两个源落在同一 RF Bank：分多个周期读取，Collector 缓存已收集操作数；这属于寄存器侧读取延迟，**不产生 LSU replay**。

### 4.3 为什么需要 Operand Collector

朴素多端口 Register File 的端口数量和面积成本很高。把 RF 分成多个单端口 Bank，再用 Collector Units 暂存各指令的操作数，可以在保持 Bank 结构较简单的同时，跨多个周期收集操作数并提高资源利用率。

## 5. Instruction Replay（指令重放）

### 5.1 课堂内容

9-10周.pdf pp.182–190：

- 结构冒险来自执行单元、寄存器/访存等硬件资源不足。
- CPU 常用暂停后续指令的方式处理结构冒险；对高线程吞吐量 GPU，广泛传播 stall 可能影响关键路径并连带暂停不需要冲突资源的 Warp。
- Replay 允许发生资源冲突的指令/子请求稍后重试，避免不必要的全局停滞。
- 一条 Warp 内存指令可能拆成多个子操作，受访存粒度和资源限制影响。

### 5.2 与 Operand Collector 的区别

- RF Bank 读取冲突：Collector 保留已经读到的操作数，冲突的读取请求顺延；不必 replay 整条 LSU 指令。
- LSU/Shared/Cache/访存资源冲突：未接受的内存子请求可能进入 replay；其他 Warp 可以继续执行。
- 因此看到“bank conflict”时必须先确认它发生在 Register File Bank 还是 Shared Memory Bank，不能直接推断要发生 Instruction Replay。

## 6. 教师 RTL 注释与架构规格对照

### 6.1 scoreboard.sv

源码教学注记说明：

- 每 Warp 最多跟踪 4 个已发射但尚未写回的目的寄存器。
- D 级生成 depvec；depvec==0 才允许 I 级发射；W 级写回后释放。
- 4 项设计动机与该模型 SP 流水线 4-cycle 延迟窗口有关。
- 记分牌关注未完成目的寄存器，不是把整个寄存器文件的所有寄存器都做一张忙闲表。

### 6.2 operand_collector.sv

源码教学注记说明：

- 4 个单端口逻辑 RF banks、8 个 Collector Units。
- 写回优先占一个 Bank，其他最多 3 个 Bank 可用于读操作数。
- RF Bank 读冲突在 Collector 内延迟，不产生 replay。
- LSU 的 Shared Bank Conflict、L1 miss、PRT 满、WDB 满等内存侧资源问题可能触发 replay；其他 Warp 可继续执行。

### 6.3 nsm.sv 的简化边界

nsm.sv 自己标注为教学简化 RTL：每周期只服务一个 Warp，没有跨 Warp Round-Robin 调度器；RF 读取简化，没有真正走 4-bank Collector 仲裁路径。

因此：
- 完整调度算法以 03 册规格为主。
- Scoreboard/Collector 的结构以 03 册规格和独立模块为主。
- 不可只读 nsm.sv 就断言完整架构不存在 Warp Scheduler 或 Operand Collector。

## 7. 课堂与 Gitee 参数差异

03周.pdf p.53 的课堂图文写有 4 个 Collector Units（每个 Unit 有若干操作数条目）；NutShellGPU 03 册 §8 和 operand_collector.sv 则设置 8 个 Collector Units。

这可能是课件参考架构与 Gitee 教学模型的参数差异。考试中：
- 若题目明确引用课堂图，按题目给出的 4 个 Unit 计算。
- 若题目明确采用 NutShellGPU 规格，按其 8 个 Unit。
- 不要把 Collector Unit 数量当作所有 GPU 的通用常数。

同理，4 个 RF Bank、每 Bank 每周期一个访问、4 个 Scoreboard entries、8 个 Collector Units、64 Warp slots 等均要标注所属模型。

## 8. 高频易错点

1. Warp Scheduler 选择 Warp；Scoreboard 判断依赖是否解除；Operand Collector 收集源操作数；Instruction Replay 处理结构/资源冲突。四者职责不同。
2. Scoreboard 的 depvec 非零表示存在未解决依赖，不等于该指令永远不能执行；依赖解除后可重新具备发射资格。
3. RF Bank conflict 与 Shared Memory Bank conflict 不是一回事；两者的地址空间、仲裁和 replay 行为不同。
4. Operand Collector 内部 RF Bank 冲突通常只是读取延迟，不等于 LSU replay。
5. Round-Robin 是基线策略，不等于所有现代 GPU 永远只用 Round-Robin。
6. 4 entries、8 Collector Units、4 banks 是 NutShellGPU 规格值；课件另有 4 Collector Units 图示，答题按指定模型。

## 9. GENERATED 自测题（非教师原题）

1. 描述 Warp Scheduler、Scoreboard、Operand Collector、Instruction Replay 各自解决的问题。
2. 某 Warp 的 depvec=0100，为什么暂时不能发射？什么事件可能清除该位？
3. 某条指令的两个源寄存器映射到同一 RF Bank，为什么不应直接说它触发了 LSU replay？
4. NutShellGPU 有 4 个 RF banks，bank=(regnum+warp_slot) mod4。给定 warp_slot=1，求 regnum 0、1、2、3 分别落在哪个 Bank。
5. 为什么大量 Warp 和逐周期切换可以隐藏长内存延迟？其硬件前提是什么？
6. 课堂图写 4 Collector Units、NutShellGPU 规格写 8，题目未说明模型时为什么不能直接背一个数字？

## 10. 来源

- [03周.pdf](Project Sources: 03周.pdf)，PDF pp.39–44、49–50、53–55。
- [9-10周.pdf](Project Sources: 9-10周.pdf)，PDF pp.4–6、56–60、66–75、91–104、106–117、141–145、163、182–190。
- [NutShellGPU 03 册 §5–8](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/03_NSM_SIMT核心微结构.md)
- [scoreboard.sv](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_hw/rtl/scoreboard.sv)
- [operand_collector.sv](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_hw/rtl/operand_collector.sv)
- [nsm.sv](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_hw/rtl/nsm.sv)
