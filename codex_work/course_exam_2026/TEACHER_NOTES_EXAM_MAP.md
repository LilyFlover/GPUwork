# 教师项目批注与考试相关内容映射（v0.1）

- 检索日期：2026-12-05（Asia/Shanghai）
- 状态：教师文档首轮审阅完成；源码注释、全部提交差异和 Gitee PR/Issue 评论尚未逐项审阅。
- 目的：把教师项目中的强调、提醒、限制、架构规格与课程大纲连接起来；不把所有工程参数都误当成考试重点。
- 分类规则：
  - **教师明确考试提示**：原文直接提到期末考试。
  - **教师教学/作业强调**：原文明确要求、提醒或评分，但不等于期末考点。
  - **考试相关性推断**：与课程大纲相连，由本项目复习整理作出的判断。
  - **工程专属细节**：只对 NutShellGPU 或 HW2 流程成立，不可泛化为所有 GPU。

## 1. 最重要的直接考试线索

### 1.1 4-lane 手算题

来源：[NutShellGPUbackend / GuidanceHW2Basic.md](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/GuidanceHW2Basic.md)，第 4.1 节参数说明；Gitee 页面显示 Zhao Di authored。

教师原文明确写明：

> RTL_NUM_LANES=4：SIMT 宽度 4，与期末考试 4-lane 手算题同构。

这是目前在两个仓库中找到的最直接考试提示。它至少说明复习时应专门练习以 4 个 Lane 为例的 SIMT 执行手算。它没有公布具体题干、分值或完整考查步骤，因此不能把某道自拟题说成教师原题。

**对应的高优先级知识：**

1. Lane、Warp、CTA/Block 的关系。
2. 每个 Lane 的 active mask 如何变化。
3. 分支分歧时如何拆分执行路径。
4. SIMT Stack 如何记录路径与 reconvergence PC。
5. 分支路径何时重新汇合，哪些 Lane 在每段路径上活动。
6. 给定分支条件时，逐步写出每条路径的 mask 和栈状态。

注意：同一份 HW2 指引还设置 RTL_SIMT_STACK_DEPTH=8，并说明项目默认值为 32。这是该次后端作业的学生规格参数，**不是**教师明确给出的期末栈深度或考试题目参数。考试题若给出其他条件，应以题面为准。

### 1.2 与 4-lane 线索相互印证的架构规格

来源：[NutShellGPU / 03_NSM_SIMT核心微结构.md](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/03_NSM_SIMT核心微结构.md)，§4.7。

该规格要求把教材图 3.2/3.3/3.4 的 4-lane 嵌套分支例子作为 SIMT Stack 强制测试。文档给出的路径骨架为：

- 初始 A，mask 1111；
- 分支后路径 B，mask 1110，以及路径 F，mask 0001；
- 内层分支产生 C，mask 1000 和 D，mask 0110；
- 在 E 汇合，最终 G 恢复全 Lane。

**考试相关性推断：高。**它与 HW2 指引明确提到的 4-lane 手算提示高度吻合，适合做第一道手算训练。但原文将它定义为模拟器强制测试，不是已经确认的期末原题。

## 2. NutShellGPU：教师规格中值得转成复习笔记的内容

### 2.1 编程模型与线程层次

来源：[01_编程模型与ABI.md](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/01_%E7%BC%96%E7%A8%8B%E6%A8%A1%E5%9E%8B%E4%B8%8EABI.md)，§1–2。

- 程序员看到的是标量线程独立执行的 MIMD 外观；硬件把 32 个线程组成 Warp，以 SIMT 方式执行。规格说明这种独立外观由编译器、SIMT Stack 和谓词共同保证。
- 线程层次为 Grid → CTA/Thread Block → Warp → Lane。
- 规格给出 CTA 内线性线程号公式：linear_tid = tx + Dx × (ty + Dy × tz)。
- 在该教学模型中，warp_id_in_cta = linear_tid / 32，lane = linear_tid % 32；Warp 静态形成，成员在生命周期内不变。
- 尾部不足一个完整 Warp 时，不存在的 Lane 的 active mask 永久为 0。

**考试相关性推断：高。**可用于线程索引、Warp/Lane 编号、二维/三维 block 线性化，以及给定线程坐标后求 warp 和 lane 的计算题。

### 2.2 同步与跨 CTA 通信

来源：[01_编程模型与ABI.md](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/01_%E7%BC%96%E7%A8%8B%E6%A8%A1%E5%9E%8B%E4%B8%8EABI.md)，§2–3、§7。

- 同一 CTA 内线程可通过 Shared Memory 通信，并使用 BAR.SYNC 同步。
- 跨 CTA 线程通过 Global 地址空间通信；同步依赖原子操作和 MEMBAR。
- 该基线不提供 Grid 级 Barrier；不能假设不同 CTA 锁步执行。
- 规格还说明该教学模型的 L1D 不保证跨 NSM 一致。

**考试相关性推断：中高。**重点是作用域、可见性、同步边界与错误假设；具体指令语义应按题目/课堂模型，不把 NutShellGPU 的实现细节直接套到所有 NVIDIA GPU。

### 2.3 SIMT 核调度与流水线

来源：[03_NSM_SIMT核心微结构.md](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/03_NSM_SIMT%E6%A0%B8%E5%BF%83%E5%BE%AE%E7%BB%93%E6%9E%84.md)。

规格开头明确说，教材第 3 章的三个调度循环是本册骨架：

1. 取指循环（Fetch）。
2. 发射循环（Issue）。
3. 寄存器访问循环（Operand Collector）。

复习时值得记录：

- SIMT Stack 与分支路径管理。
- Warp Scheduler 的 round-robin 基线策略。
- Scoreboard 对未完成目的寄存器和指令依赖的跟踪。
- Operand Collector 对寄存器操作数读取的收集与仲裁。
- Register File bank 资源冲突。
- 因执行部件、寄存器端口或访存资源未就绪而发生的 stall/replay。

**考试相关性推断：高。**课程大纲明确列有 Warp Scheduling、Scoreboard、Operand Collector、Instruction Replay 和 One/Two/Three-Loop 等概念。应优先掌握机制、依赖关系和为什么会停顿；规格中的每个队列容量、周期时序和寄存器编号不必先全部背诵。

### 2.4 存储系统、Shared Bank Conflict 与 Global Coalescing

来源：[04_存储系统微结构.md](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/04_%E5%AD%98%E5%82%A8%E7%B3%BB%E7%BB%9F%E5%BE%AE%E7%BB%93%E6%9E%84.md)。

**Shared Memory：**

- 该规格设置 32 个 Bank，每个 Bank 宽 32 bit（4 Byte）。
- 教学模型的 Bank 映射为 bank = (shared 内字节地址 / 4) mod 32。
- 同一拍中多个 Lane 请求同一 Bank 的不同地址会冲突；多个 Lane 请求同一地址可广播。
- 冲突请求可被拆分并 replay。

**Global/Local Coalescing：**

- 规格以 32B sector 组织访问；每条 128B cache line 包含 4 个 sector。
- 文档把 32 个 Lane 都落在同一 128B line 描述为最好情况；最坏情况下可形成 32 个 line 请求。
- 应从 Lane 地址集合、sector 覆盖、对齐和访问宽度分析，而不是只看源代码表面是否有数组。

**考试相关性推断：高。**与课程讲义中的 Memory Coalescing、Shared Memory、访存事务和 Bank Conflict 直接对应，适合做地址映射与事务数手算。

**重要边界：**以上 Bank 数量、映射公式、32B sector、128B line 等是 NutShellGPU 这份教学架构的具体规格。只有题目明确采用该模型时，才按这些数值计算；不要把它们当成所有 GPU/所有 CUDA 代际的普遍固定参数。课堂讲义模型、NutShellGPU 模型和现代 NVIDIA 文档模型要分开记录。

### 2.5 总览规格中的数值

来源：[00_总览与配置参数.md](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/00_%E6%80%BB%E8%A7%88%E4%B8%8E%E9%85%8D%E7%BD%AE%E5%8F%82%E6%95%B0.md)。

本册给出 NSM 数量、Warp 槽位、寄存器堆、L1/L2、Shared、GDDR5、NoC 和延迟/吞吐参数。文档把该设计定位为教科书式基线 GPU，并说明其公开资料对标 Fermi/Kepler 时代，不含图形管线。

**考试相关性推断：中。**适合用来理解部件如何连接、延迟与吞吐如何区分、资源约束如何影响驻留；其中 1000 MHz、16 NSM、64 Warp 槽、具体 cache 容量等属于 NutShellGPU 配置，不应直接作为现代 NVIDIA GPU 的通用答案。

### 2.6 【F】标记的含义

03、04 册将部分小节标为【F】，并在文首说明这是功能模拟器需要实现的功能语义；其他时序/结构细节可能属于周期模拟器实现。

**这不是“考试重点”星标，也不是教师公布的分值标记。**知识库必须保留这一语义，不能因为某节有【F】就自动提高考试优先级。

## 3. NutShellGPU HW1 指导：与 CUDA 编程考点的联系

来源：[GuidanceHW1Basic.md](https://gitee.com/gpuap/nutshellgpu/blob/master/GuidanceHW1Basic.md)。

该文件是大作业一指导，不能把作业要求直接等同于期末考试范围。但其中多项内容与课程 CUDA 编程知识域重合：

- 线程索引解码与 NCHW/OIHW 数据布局。
- 手写卷积、ReLU、Pooling、Dense/Argmax 等 Kernel。
- 明确要求不得使用 cuDNN/cuBLAS，属于该作业的实现约束，不自动代表期末考试的统一禁用条款。
- 教师提示重点检查索引计算，要求学生能解释线程号到输出坐标的映射。
- 优化提示包括 Shared Memory Tiling、Loop Unrolling、Constant Memory、减少分支、Coalesced Access、Vectorized Load、Block Size 与 Occupancy。
- 计时要求覆盖完整请求，而不是只测 Kernel；文档明确把文件读取、预处理、H2D、推理、D2H 和同步纳入完整请求计时，CUDA 初始化和预热排除在外。

**考试相关性推断：中高。**建议把线程索引、数据布局、访存合并、Shared Tiling、同步和 Occupancy 作为 CUDA 编程复习题；HW1 的 MNIST 数据集、网络结构、评分档位和计时轮数属于作业特定要求，不作为期末通用事实。

## 4. NutShellGPUbackend：课程 HW2 中可复习的部分

### 4.1 明确与考试相连的内容

来源：[GuidanceHW2Basic.md](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/GuidanceHW2Basic.md)，§4.1。

- 4-lane SIMT 宽度与期末 4-lane 手算题直接关联。
- 该项目的 SIMT Stack Depth=8 是作业规格参数；不要误认为考试题一定使用深度 8。
- 作业中的 4-lane 设计可与 NutShellGPU 03 册的 4-lane 嵌套分支示例配合复习。

### 4.2 RTL→GDS 流程：作为背景，不列为当前核心考点

来源：[NutShellGPUbackend README](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/README.md) 与 [实验指南.md](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/%E5%AE%9E%E9%AA%8C%E6%8C%87%E5%8D%97.md)。

流程包括综合、Floorplan、Placement、CTS、Global Route、Detailed Route、RC Extraction、STA、GDS 生成与 DRC/LVS 检查。

HW2 指引强调全流程耗时、瓶颈分析、结果文件核对和架构标注版图。DRC/LVS 的特定验收说明属于该仓库的课程流程约定。

**考试相关性推断：低至中。**可以了解 RTL 如何进入物理实现、各阶段大致做什么，以及性能分析不能只看单个阶段；目前课程大纲没有把 OpenROAD 命令、Sky130 参数或 DRC/LVS 流程列为核心考试知识，不应挤占 SIMT/CUDA/访存复习时间。

### 4.3 教师对学习与报告的要求

HW2 指引强调：

- 不要为了排名私自改变冻结 RTL 规模，否则测量口径不一致。
- 报告数字必须逐项对应 CSV 和日志，不能让 AI 猜数字。
- 图片应来自真实终端和 KLayout，不应由 AI 生成。
- 报告中的每个结论学生都应能讲清楚。
- 思考题要求说明若用 H20 加速，会选择哪个阶段以及原因。

这些是作业执行和学术诚信要求，不是期末考试题目本身；但“控制实验变量、读懂指标、解释瓶颈、核对证据”的方法值得保留。

## 5. 应排除或谨慎处理的内容

### 5.1 教师内部材料标记

仓库中可见文件名 GPU加速实施手册.md，其文档头部标注“教师版，仅本地，不入 gitee”，并标明教师/助教内部、含参考实现与验收要点、禁入学生仓库。

**处理决定：不把该文件内容导入学生考试知识库，不复制其参考实现、验收答案或内部讲评细节。**本文件只记录其存在及其自身的保密标记。若课程教师另行明确授权学生使用，再由项目负责人确认后处理。

### 5.2 版本/目录描述不一致

NutShellGPU 仓库页面的简短项目描述仍出现“八册架构规格文档”，但当前 README 和 NutShellGPU_spec 目录列出 00–10 共 11 册。登记时以实际目录和 README 的 11 册列表为准，同时保留这一描述不一致记录。

### 5.3 不把教学模型数值泛化

NutShellGPU 是课程自研教学架构。其具体时钟、NSM 数量、缓存容量、Bank 数、事务组织和模拟延迟只描述该模型。复习时要标记“NutShellGPU 模型值”，与课堂抽象、NVIDIA 具体代际和现代 CUDA 文档分开。

## 6. 当前考试优先级建议（推断，不是官方分值）

| 优先级 | 内容 | 依据 |
|---|---|---|
| A：优先练习 | 4-lane 分支分歧、active mask、SIMT Stack、路径再收敛 | HW2 指引明确提到期末 4-lane 手算；03 册有 4-lane 嵌套分支例子 |
| A：优先练习 | Thread/CTA/Warp/Lane 层次与线性索引 | 01 册明确给出线性化与 Warp/Lane 映射；课程大纲包含 CUDA 编程模型 |
| A：优先练习 | Warp Scheduling、Scoreboard、Operand Collector、依赖与 stall | 03 册结构与课程大纲对应 |
| A：优先练习 | Global Coalescing、Shared Bank Conflict、Shared Tiling | 04 册与 HW1 指导、课堂访存合并讲义相互对应 |
| B：理解机制 | 同步边界、原子、MEMBAR、L1/L2/NoC/DRAM | 01/04 册与课程存储系统知识域对应 |
| B：理解机制 | Occupancy、寄存器/Shared 资源约束、延迟隐藏 | 00/03 册与课程架构知识域对应 |
| C：了解即可 | NTAS1 每条指令编码、模拟器实现契约、全部时序参数 | 属于自研模拟器的深入实现细节，尚无明确期末提示 |
| C：了解即可 | OpenROAD 命令、Sky130、详细 DRC/LVS、具体物理设计工具配置 | 属于 HW2 后端工程，不在当前大纲核心知识域中 |

## 7. 建议从这些来源制作下一批知识条目

1. knowledge/simt_branch_reconvergence_4lane.md：以 4-lane 嵌套分支示例逐步写出 mask、路径和 reconvergence。
2. knowledge/warp_scheduler_scoreboard.md：整理三调度循环、RR、Scoreboard、Operand Collector 和 stall 原因。
3. knowledge/shared_bank_conflict.md：给定地址计算 bank，识别冲突/广播。
4. 将现有 knowledge/memory_coalescing.md 与 04 册 32B sector / 128B line 模型并列对照，明确课堂模型、NutShellGPU 模型和现代 CUDA 文档模型的差异。

所有自拟练习题标记 GENERATED，不伪装成教师原题。教师明确考试提示只保留原始来源链接和原文依据。