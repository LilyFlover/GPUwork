# 教师项目批注与考试相关内容映射（v0.8）

- 检索日期：2026-12-05（Asia/Shanghai）
- 状态：教师文档与关键 RTL 教学注释首轮审阅完成；已定位 SIMT 课堂 PPT 页码并建立 4-lane 专题笔记；已静态检查 FuncSim 与 CycleSim 语义调用关系，嵌套 SSY/RTL R2 疑点仍待独立核查；已补充 GPU 总体架构/NoC/L2/DRAM、CUDA 索引/同步/Tile，以及 OpenCL/OpenACC/OpenMP/MPI/Multi-GPU 课堂页码映射。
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
2. knowledge/warp_scheduler_scoreboard_operand_collector.md：整理三调度循环、RR、Scoreboard、Operand Collector 和 stall 原因。
3. knowledge/shared_bank_conflict.md：给定地址计算 bank，识别冲突/广播。
4. 将现有 knowledge/memory_coalescing.md 与 04 册 32B sector / 128B line 模型并列对照，明确课堂模型、NutShellGPU 模型和现代 CUDA 文档模型的差异。

所有自拟练习题标记 GENERATED，不伪装成教师原题。教师明确考试提示只保留原始来源链接和原文依据。

## 8. RTL 源码注释中的教学解释（关键模块首轮审阅）

**审阅范围：**NutShellGPU master / NutShellGPU_hw/rtl 的 simt_stack.sv、scoreboard.sv、operand_collector.sv、nsm.sv、l1d.sv、dram_ctrl.sv。源码头部标注 Author: Di Zhao, Trae CN，并列出学生改进贡献者；因此这里记录为仓库中的教学注释，不对每一行注释作个人作者归属推断。

### 8.1 SIMT Stack：为什么需要 post-dominator / IPDOM

来源：[simt_stack.sv](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_hw/rtl/simt_stack.sv)，模块开头教学注记；对应 03 册 §4。

- Warp 内 Lane 锁步执行；条件分支使 taken 与 fall 两组 Lane 需要分开执行。
- 两条路径可以串行执行，但必须在二者都必经的控制流汇合点会合，即 post-dominator。
- 编译器静态求 immediate post-dominator（IPDOM），在分歧前发射 SSY，把再收敛地址 RPC 压入 SIMT Stack。
- 栈项保存 RPC、NextPC、active mask、dflag；TOS 决定下一条 PC 与当前 active mask。
- 嵌套分歧通过栈式管理实现内层先汇合、外层后汇合。
- 源码注释还解释路径重排：优先执行 active Lane 更多的路径，以限制栈深。
- 注释明确提到 pre-Volta 风格 SIMT 语义可能出现 SIMT deadlock：先到达再收敛点的 Lane 被挂起，无法执行释放锁的路径；示例测试 t_cas_spinlock 预期 ERR_DEADLOCK。

**考试相关性推断：高。**除 4-lane mask 手算外，应理解“为什么需要 IPDOM”“SSY 的作用”“路径串行与再收敛”以及 SIMT Stack 对控制流的管理。死锁例子作为机制理解，不假定一定出题。

### 8.2 Scoreboard：为什么是 4 项/warp

来源：[scoreboard.sv](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_hw/rtl/scoreboard.sv)，模块开头教学注记。

- 每 Warp 最多追踪 4 个已发射、尚未写回的目的寄存器。
- D 级生成 depvec；只有 depvec==0 的指令才可在 I 级发射；W 级写回后释放对应项。
- 追踪的是未完成目的寄存器，而不是存储全部寄存器依赖图。
- 注释解释 4 项与该模型 SP 流水线 4 拍延迟相对应：同一 Warp 连续发射 4 条 ALU 指令后，第 5 条若依赖第 1 条结果就必须等待。
- 在该模型的顺序发射/collector 约束下，简单 scoreboard 可检测 RAW/WAW/WAR。

**考试相关性推断：高。**重点是 scoreboard 如何检测依赖、依赖未解除时为什么不能 issue，以及它如何避免流水线冒险；4 项容量和 SP=4 是本模型参数。

### 8.3 Operand Collector：寄存器 Bank 冲突与 Replay 的区别

来源：[operand_collector.sv](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_hw/rtl/operand_collector.sv)，模块开头教学注记。

- 该模型用 4 个单端口逻辑 RF bank 和 8 个 collector unit。
- 写回优先占用一个 bank，其他最多 3 个 bank 可用于读操作数。
- 同 bank 读冲突在 collector 内延迟，不产生 replay。
- LSU 的 Shared Bank Conflict、L1 miss、PRT 满、WDB 满则可能触发 replay；指令留在 ibuf，下拍重试，其他 Warp 继续执行。
- 教学注记反对把单一全局 stall 传播到所有 Warp，因为这会损失 GPU 通过其他 Warp 隐藏延迟的机会。

**考试相关性推断：高。**尤其适合比较 register-bank conflict、memory-system replay 与 global pipeline stall 的差异。

### 8.4 NSM 顶层 RTL 的简化边界

来源：[nsm.sv](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_hw/rtl/nsm.sv)，模块开头“与真实硬件的简化差异”教学注记。

该文件明确说明此顶层 RTL 是教学简化版，包含以下限制：

- 每个时钟只服务一个 Warp，没有跨 Warp round-robin 调度器。
- RF 读取简化，没有真正走 Operand Collector 的 4-bank 仲裁路径。
- I-Cache 简化为单周期命中。
- BRA 按统一跳转处理，不模拟 Lane 分歧。
- L1D 仅例化，测试程序没有驱动访存接口。

**重要使用规则：**不能只读 nsm.sv 就断言完整 NutShellGPU 架构没有 Warp 调度或分支分歧。理解完整机制时，以 01/03/04 册规格与相应模拟器为主；nsm.sv 用来学习该教学 RTL 顶层及其明确简化范围。

### 8.5 L1D：非停滞接口与一致性限制

来源：[l1d.sv](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_hw/rtl/l1d.sv)，模块开头教学注记。

- L1D 资源不足时返回拒绝，由 LSU replay，不把全局 stall 向流水线深处传播。
- 接口区分 accept、replay、miss；accept 与 miss 可以同时为真，表示请求已接受但要等待 fill。
- 该教学模型的 L1D 之间不互保一致；可写共享数据需通过 L2 与 MEMBAR.GL/原子等机制管理。
- VI/VT 的动机是避免每次访问先经过 MMU 翻译；代价与 alias/跨 NSM 一致性限制由基线恒等映射和软件策略规避。

**考试相关性推断：中高。**适合帮助理解 cache miss、MSHR/PRT、replay 和缓存一致性边界；具体 VI/VT 参数属于模型扩展。

### 8.6 DRAM Controller：FR-FCFS

来源：[dram_ctrl.sv](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_hw/rtl/dram_ctrl.sv)，模块开头教学注记。

- 每通道 8 个 Bank，各自维护行缓冲状态。
- 通道命令/数据总线由各 Bank 共享。
- FR-FCFS：优先服务 row hit；否则选择最老请求。
- tCAS/tRCD/tRP/tRAS/tRC 等时序决定命令可发射条件；总线竞争也会造成排队。

**考试相关性推断：中。**若课程存储系统章节讲 DRAM Bank、Row Buffer、Row Hit 与调度，可作为示例；具体 GDDR5 数值是 NutShellGPU 模型参数。

## 9. PROGRAMMING_GUIDE 的教材交叉引用

来源：[NutShellGPU/PROGRAMMING_GUIDE.md](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/NutShellGPU/PROGRAMMING_GUIDE.md)。

该指南直接把实现内容映射到教材章节/页码（以下是**教材页码，不是课堂 PPT 页码**）：

- 第 1 章 §1.2 GPU Hardware Basics，p.2：整体 GPU 芯片结构。
- 第 3 章 §3.1 One-Loop Approximation，p.22。
- 第 3 章 §3.1.1 SIMT Execution Masking，p.23。
- 第 3 章 §3.1.2 SIMT Deadlock and Stackless SIMT Architectures，p.26。
- 第 3 章 §3.1.3 Warp Scheduling，p.31。
- 第 3 章 §3.3 Three-Loop Approximation，p.35。
- 第 3 章 §3.4 Research Directions on Branch Divergence，p.41。
- 第 4 章 §4.1 First-Level Memory Structures，p.67。
- 第 4 章 §4.1.1 Scratchpad Memory and L1 Data Cache，p.68。
- 第 4 章 §4.3 Memory Partition Unit，p.75。
- 第 4 章 §4.3.3 Memory Access Scheduler，p.76。

指南还给出执行掩码关系：

exec_mask = tos.mask & guard_mask & lane_valid

其中分别代表 SIMT 栈顶掩码、谓词保护掩码和 Lane 有效位。指南指出遗漏 guard_mask 会使受谓词保护的 BRA 行为错误，导致控制流错误。

**考试相关性推断：高。**这一公式很适合结合 4-lane mask 题理解“栈掩码”和“谓词掩码”不是同一个东西。不要把教材页码误填为课堂讲义页码；后续仍需对照课程 PDF 页码。

## 10. 源码审阅范围与未完成项

已完成关键文件首轮阅读：simt_stack.sv、scoreboard.sv、operand_collector.sv、nsm.sv、l1d.sv、dram_ctrl.sv，以及 PROGRAMMING_GUIDE.md。

尚未完成：

- 全部 RTL 的逐行注释审阅（例如 noc.sv、l2.sv、pkg/defines）。
- NutShellGPU C++ FuncSim/CycleSim 对应实现的交叉核对。
- 两仓库全部提交历史、差异和公开 PR/Issue 评论的系统性审阅。
- 与课堂 PPT 精确页码的三向映射。

后续不能把源码教学简化当作完整架构规格；所有模型特定值继续加 NutShellGPU 标签。

## 11. 课堂 PPT 页码映射（PDF 页码，非教材页码）

本轮通过 Project Sources 重新读取了课程 PDF，确认以下页码与 SIMT 分支/再收敛直接相关：

- **03周.pdf，PDF pp.36–48**：SIMT 核架构与前端；pp.46–47 说明 Per-Warp Reconvergence Stack、每个 Warp 独立栈、mask、PC/RPC/Active Mask，并用 T1–T4 展示栈状态；p.48 转入后续内容。考试相关性：高，适合作为 SIMT Stack 与 mask 的课堂基础。
- **9-10周.pdf，PDF pp.20–25**：SIMT Execution Mask；p.20 解释 SIMT Stack 对嵌套控制流的价值；pp.21–23 展示嵌套 CUDA C、PTX assembly 与 SIMT Stack operation 示例；pp.24–25 说明 reconvergence point 和 immediate post-dominator。考试相关性：很高，是理解 R1/R2、SSY/IPDOM 的课堂主线。
- **周05.pdf，PDF pp.4–10**：Warp as Scheduling Units、32-thread Warp、线程块线性化、Warp 内 SIMD 执行、Control Divergence 定义及示例。考试相关性：高，作为分支分歧前置概念。
- **11周2.pdf，PDF p.26**：Research Directions on Branch Divergence 中 per-warp SIMT Stack 在分支收敛时的隐式同步和线程合并作用。考试相关性：中，偏研究方向背景，不应取代基础手算。

**来源边界：**课堂 PPT 的 T1–T4 / PTX 示例与 NutShellGPU 03 册 §4.7 的 A/B/F/C/D/E/G 四 Lane mask 路径是两组不同的示例。教师明确提到期末 4-lane 手算题的直接线索仍是 NutShellGPUbackend GuidanceHW2Basic.md §4.1；不能声称 PPT 中的图就是该考试原题。

## 12. 4-lane 专题笔记与实现核查项

- 已建立 [knowledge/simt_branch_reconvergence_4lane.md](knowledge/simt_branch_reconvergence_4lane.md) v0.2，按 03 册 §4.1–4.7 进行符号化推演，并明确不是教师原题/官方题解。
- 规格路径给出的 popcount 次序：外层 1110（3 Lane）先于 0001（1 Lane）；内层 0110（2 Lane）先于 1000（1 Lane）。
- 两个汇合点范围不同：E 只合并 B 路径中的 3 个 Lane（1110）；G 才合并外层 B/F（1111）。
- 规格 §4.4 有 R1/R2；FuncSim pop_reconverge 可见两条规则；当前 RTL simt_stack.sv 的 op_advance 未显式实现规格中的 R2 条件。
- 另有嵌套 SSY 下层 nextpc 保存细节待核查；当前 C++/RTL SSY 代码均未看到显式更新旧 TOS。此为静态疑点，未运行，不能宣称已证实为运行时 Bug。
- t_diverge.cpp 的 test_nested_divergence 在 sync 错误时也将错误被检测到计为通过，不能单独证明嵌套路径成功执行或完整 R1/R2 轨迹正确。
- 详细推演、代码位置与验证边界见上述专题笔记第 5–8 节。



## 13. FuncSim/CycleSim 嵌套 SSY 静态追踪

### 13.1 CycleSim 不是独立 SIMT Stack 实现

来源：[cycle_sim.cpp](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_sim/timing/cycle_sim.cpp)。

- CycleSim 的设计注释说明它复用 FuncSim 维护架构状态，在其上叠加时序状态。
- writeback_tick 提交时调用 func.execute_inst(w, inst, exec_mask)，所以 SIMT Stack/PC 的功能语义仍由 FuncSim 提供。
- 因此 CycleSim 不能作为与 FuncSim 独立的 SIMT Stack 正确性验证。

### 13.2 t_diverge.cpp 的嵌套 PC 路径疑点

来源：[t_diverge.cpp](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_sim/tests/t_diverge.cpp)、[func_sim.cpp](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_sim/func/func_sim.cpp)。

- 测试外层 SSY 位于 PC 0x18，外层 BRA 位于 0x20，奇数 Lane taken 到 0x68，偶数 Lane fall-through 从 0x28 开始。
- 两组各 16 Lane，按 popcount tie 规则 taken（奇数）先执行；之后偶数路径在 PC 0x40 执行内层 SSY（join 0x60），在 0x48 执行内层 BRA。
- 内层 join PC 0x60 执行 BRA 0x78。FuncSim OP_SSY 新建 PC+8 帧，但未显式更新下层偶数路径帧；pop_reconverge 的中间帧分支也不更新该帧 nextpc。
- 静态追踪显示内层父项 R2 弹出后，下层偶数帧可能仍指向 0x40，从而再次执行内层 SSY，而非继续到 0x78。
- 这是源码级疑点，不是已运行确认的 Bug；没有构建、运行或修改教师仓库。
- test_nested_divergence 若 sync 返回错误也可通过，因此现有测试不足以排除该疑点。

更完整的逐步分析见 [4-lane SIMT 专题笔记](knowledge/simt_branch_reconvergence_4lane.md) §8.6–8.7。


## 14. Global Coalescing 与 Shared Bank Conflict 的教师材料对照

### 14.1 课堂页码

- **周05.pdf PDF pp.32–40**：DRAM Burst Section（p.32）、Coalesced Loads（p.33）、Un-coalesced Loads（p.34）、判断连续访问的索引形式（p.35）、二维 C 数组线性布局（p.36）、矩阵乘法 B 合并访问/A 不合并访问（pp.38–39）、输入 Tile（p.40）。
- **03周.pdf PDF pp.96–98**：Shared Memory 的 scratchpad 作用、Bank 概念、无冲突/二路冲突示意。
- **03周.pdf PDF pp.53–55**：Operand Collector 和 Register File Bank Conflict；这与 Shared Memory Bank Conflict 是不同资源问题。

### 14.2 Gitee 教师规格

- NutShellGPU 04 册 §2：32 banks × 32 bit；bank = (shared byte address / 4) mod 32；同一 Bank 的不同地址请求冲突，同一地址读广播/多播；冲突子集 replay。
- NutShellGPU 04 册 §3：按 32B sector 规范化 global/local 访问，再映射到 128B line；line=sector>>2；该模型把所有 Lane 位于同一 128B line 视为最好情况（1 line request、最多 4 sectors），最坏 32 line requests。
- HW1 Guidance §4.7：把 Shared Memory Tiling 和 Coalesced Access 列为调优选项；要求逐项修改、逐次测量。这是作业指导，不是直接期末提示。

### 14.3 发现的两处需要保留的文字/映射歧义

1. **Shared 同址访问：**03周.pdf p.97 的文字称多个 Thread 访问同一 Bank 的同一地址会造成 bank conflict；NutShellGPU 04 册 §2.2 和当前 NVIDIA CUDA Programming Guide 2.3.4.2 则说明同址读取采用 broadcast，bank conflict 指同一 Bank 的不同地址。保留原文并标记冲突，不擅自改写教师 PPT。
2. **HW1 的 co 维度建议：**HW1 §4.7 写“按 co 维度相邻”；但 §4.4 及 tiny_lenet 参考 Kernel 的线性线程映射是 ox=t%H（ox 最快变化），配合 NCHW/OIHW，固定 co 时相邻 ox 可让 input/output 地址连续。若 co 指输出通道，则与参考映射不完全一致。应按具体 input/weight/output 地址分别推导，等待澄清，不自行改写。

### 14.4 现代 CUDA 口径

NVIDIA CUDA Best Practices Guide 10.2.1 指出：compute capability 6.0 及以上，Warp 访问合并按所需 32-byte transactions 计数；对某些 compute capability 5.2 且启用 L1 caching 的情形采用 128-byte aligned segments。Shared Memory 2.3.4.2 说明同址读取广播、不同地址同 Bank 才产生冲突。

这些官方规则用于对照和理解；做题仍应优先遵循题面明确指定的硬件模型/代际。

### 14.5 考试相关性分级

- Memory Coalescing：高（课程专门讲授，HW1 调优指导有明确强调）；尚未找到教师明确写“期末必考”的直接句子。
- Shared Memory Bank Conflict：高（03周课堂讲义和 NutShellGPU 04 册均有专节）；需特别记住 p.97 的同址措辞存在来源冲突。
- Register File Bank Conflict：高（03周 Operand Collector 讲义、9-10周 One/Two/Three-Loop 相关内容）；不得与 Shared Memory Bank Conflict 混为一谈。

知识笔记：
- [memory_coalescing.md](knowledge/memory_coalescing.md) v0.2
- [shared_memory_bank_conflict.md](knowledge/shared_memory_bank_conflict.md) v0.1


## 15. Warp Scheduling、Scoreboard、Operand Collector 与 Instruction Replay

### 15.1 课堂 PDF 页码

- **03周.pdf pp.39–44**：SIMT 核取址、译码、I-Buffer、发射；p.43 明确写 Round-Robin Priority；p.44 写发射后执行、Scoreboard 目的寄存器保留和 SIMT Stack 更新。
- **03周.pdf pp.49–50**：Scoreboard，解释 RAW/WAR/WAW 数据冒险、记分牌在发射阶段与 Warp Scheduler/SIMT Stack 协作。
- **03周.pdf pp.53–55**：Operand Collector、RF Bank 冲突、Bank 仲裁与操作数收集时序。
- **9-10周.pdf pp.66–75**：理想内存系统下的 Warp Scheduling、细粒度多线程、Round-Robin 和延迟隐藏。
- **9-10周.pdf pp.91–104**：Two-Loop Approximation / Scoreboard，从传统寄存器忙闲表到 Coon 式短表项/依赖位向量。
- **9-10周.pdf pp.106–117、141–145、163**：Three-Loop Approximation、Banked Register File、Operand Collector 微结构和时序。
- **9-10周.pdf pp.182–190**：Instruction Replay 与结构冒险，比较 CPU stall 和 GPU replay 的取舍。
- **9-10周.pdf pp.56–60**：收敛屏障与 spin-lock 的 Warp 调度研究示例，属于扩展背景。

### 15.2 NutShellGPU 规格与 RTL

- 03 册 §5：Warp 发射资格、Round-Robin 游标、每周期扫描并选择第一个合格 Warp。
- 03 册 §6 / scoreboard.sv：每 Warp 4 项短记分牌；D 阶段生成 depvec，depvec==0 才可发射；写回释放项并清除 I-Buffer 对应依赖位。
- 03 册 §7–8 / operand_collector.sv：4 个单端口 RF banks、8 个 Collector Units、写回优先、最多 3 个 Bank 读名额；RF bank 读冲突由 Collector 延迟吸收，不产生 LSU replay。
- nsm.sv：教学简化 RTL 明确没有完整跨 Warp RR 调度器，也没有真实 4-bank Collector 仲裁路径；不能用该简化顶层否定完整架构规格。

### 15.3 课件与 Gitee 参数差异

03周.pdf p.53 的课堂图文标注 4 个 Collector Units；NutShellGPU 03 册 §8 和 operand_collector.sv 则是 8 个 Collector Units。应将其记录为课堂参考架构与当前 Gitee 教学模型之间的参数差异。题目若指定模型，按题目；不能把任一数字泛化为所有 GPU 的常数。

### 15.4 概念边界

- Warp Scheduler：选择哪个 Warp 发射。
- Scoreboard：判断数据依赖是否解除。
- Operand Collector：从 RF banks 收集操作数并仲裁读取。
- Instruction Replay：结构/资源冲突后的重试机制。
- RF Bank Conflict、Shared Memory Bank Conflict、Global Memory Coalescing 是三种不同问题；尤其 RF Bank conflict 在 NutShellGPU Collector 中通常只是读取延迟，不应直接说成 LSU replay。

未发现教师在两个 Gitee 仓库中直接写明上述每项“期末必考”；当前高优先级是依据课堂覆盖、大纲知识域与教师规格的考试相关性推断。

知识笔记：[warp_scheduler_scoreboard_operand_collector.md](knowledge/warp_scheduler_scoreboard_operand_collector.md) v0.1。


## 16. GPU 总体架构、NoC、L2 与 DRAM

### 16.1 课程范围与课堂页码

- 02周-2026秋.pdf pp.5–6：第 3–6 周 GPU 架构范围明确包括总体架构、SIMT 核、NoC、L2、访存系统。
- 03周.pdf pp.8–9：从 CUDA 到 GPU 的总体结构；p.9 GPGPU-Sim 示意包含 SIMT Cluster/Core、Interconnection Network、访存单元和片外 DRAM。
- 03周.pdf pp.34–37：SIMT Core 前端、缓存子系统、SMem/L1 D$/Texture/Constant Cache、片上网络与细粒度多线程。
- 03周.pdf pp.94–100：Register File、Shared Memory、L1 Cache、Constant Cache。
- 03周.pdf pp.102–103：CTA 调度。
- 周05.pdf pp.24–30：DRAM Core Array、Burst、Banking 与 GPU off-chip memory subsystem；p.30 的 RTX6000/GDDR6 多通道示例不是 NutShellGPU 参数。

### 16.2 NutShellGPU 教师架构规格

来源：00 册 §§2–4.4、04 册 §§7–9、11–12。

- 00 册把 NutShellGPU 定位为教科书基线，整体对标 Fermi/Kepler 时代公开资料，不包含图形管线；不可把规格值泛化成现代 NVIDIA GPU 的统一参数。
- 系统层级：Host/PCIe → Command Processor/CTA Distributor → 4 GPC/16 NSM → NoC crossbar → 6 MP → GDDR5 channels。
- 每 MP：2 个 128 KiB L2 slices、FB scheduler（FR-FCFS）、ROP atomic unit、一个 GDDR5 channel interface。
- L2：8-way、128B line、4×32B sector、128 sets、LRU、64 MSHR/slice；全片 1.5 MiB。
- NoC：16 NSM + 6 MP crossbar ports、8B flit、REQ/RSP 两条 virtual channels、router 1 cycle、link 1 cycle/flit、Round-Robin 仲裁；功能模拟器可退化成直接调用 MP 的函数模型。
- DRAM：6 个 GDDR5 channels，每通道 32-bit/8 banks/1 GiB；32B burst atom；合计 120 GB/s。
- FB scheduler：FR-FCFS，先服务可用 row hit，再服务最老读请求；写队列按阈值排空。
- 00 册 1 GHz 时序表：L1D hit 30 cycles、L2 hit（含 NoC 往返）180 cycles、DRAM row hit 400 cycles、row miss 400+tRP+tRCD≈424 cycles；均为模型名义值、不含排队，不是实际 GPU 实测延迟。

### 16.3 课堂覆盖与 Gitee 补充边界

当前课堂 PPT 给出 GPU/NoC/DRAM 高层结构和 DRAM banking/burst 直觉；NoC flit/virtual channel、L2 slice 组相联参数、MP hash 和 FR-FCFS 细节主要来自教师 Gitee 规格。答题时需标注来源层级，不要说成课堂 PPT 已逐条讲授。

知识笔记：[gpu_overview_noc_l2_dram.md](knowledge/gpu_overview_noc_l2_dram.md) v0.1。

## 17. CUDA 线程索引、同步与 Tiled Parallel Patterns

### 17.1 课堂 PDF 页码

- **04周.pdf pp.24–28**：Host/Device、Grid/Block/Thread、1D 全局线程索引、Block 内合作。
- **04周.pdf pp.48–52**：多维 Grid、二维图像、Row-major、PictureKernel、16×16 Block launch。
- **04周.pdf pp.82–86**：CUDA Memory Spaces、变量 scope/lifetime、Shared Memory。
- **04周.pdf p.107**：__syncthreads() 的 Block 屏障规则。
- **04周.pdf pp.114–116**：Tiled Matrix Multiplication Kernel。
- **04周.pdf pp.120–133**：任意尺寸矩阵、Tile 边界条件与矩形矩阵扩展。
- **周05.pdf pp.4–6**：多维 Block 的 Row-major 线性化与 Warp 分组；不要依赖 Warp 内或 Warp 间执行顺序。
- **周05.pdf pp.44–64**：1D/2D Convolution、Ghost Elements、1D Tiled Convolution。
- **周05.pdf pp.68–73**：Pitch、图像矩阵和 Constant Mask。
- **周05.pdf pp.79–88**：Tiled Convolution 数据复用估算。

### 17.2 NutShellGPU 编程模型规格

来源：01 册 §§1–3、7；04 册 §13。

- 01 册 §2 给出 x-fastest 3D 线性化公式、Warp ID/Lane 计算和静态 Warp 成员。
- 01 册 §2.2：同 CTA 通过 Shared + BAR.SYNC；跨 CTA 通过 Global + Atomic/MEMBAR；基线不提供 grid-level barrier。
- 01 册 §7：BAR.SYNC 必须由 CTA 所有有效线程无条件到达；MEMBAR 只约束内存顺序、不等待其他线程；Atomic 提供单操作原子性。
- 04 册 §13：弱序、vmem/smem 计数与 CTA/GL/SYS fence 的实现边界。

### 17.3 两处必须保留的课堂/规格边界

1. 周05.pdf pp.5–6 说明多维 Block 按 Row-major 线性化并切分 Warp，同时提醒不要依赖 Warp 执行顺序；NutShellGPU 固定 32 lanes 是其教学模型条件。
2. 04周.pdf p.131 的文本提取在 __syncthreads() 之前显示关闭输出有效性 if 的右花括号，屏障位于外层 tile 循环内、输出条件之外；按当前提取顺序与 p.107 的全 Block barrier 规则一致，未发现屏障被条件化的证据。

知识笔记：
- [cuda_indexing_sync_tiled_patterns.md](knowledge/cuda_indexing_sync_tiled_patterns.md) v0.1。
- [gpu_overview_noc_l2_dram.md](knowledge/gpu_overview_noc_l2_dram.md) v0.1。

### 17.4 考试相关性判断

GPU 总体架构/NoC/L2/DRAM 与 CUDA 索引/同步/Tile 均为课程大纲和课堂直接覆盖的高相关知识域；尚未发现教师明确写明这些具体细节“期末必考”。当前唯一明确提到期末 4-lane 手算题的教师直接提示仍是 NutShellGPUbackend GuidanceHW2Basic.md §4.1。


## 18. OpenCL / OpenACC / OpenMP / MPI 与 Multi-GPU

### 18.1 课堂 PDF 页码

来源：周07.pdf（155 页，第六课）。

- **OpenCL pp.4–14**：跨设备数据并行、NDRange/Work-group/Work-item、SPMD、Work-group 协作和同步边界。
- **OpenCL pp.15–20**：Device/Compute Unit/Processing Element、Global/Constant/Local/Private Memory、Context。
- **OpenCL pp.21–33**：Context/Command Queue、Buffer、Host↔Device Transfer、Program/Kernel 编译、Kernel 参数与 NDRange launch。
- **OpenACC pp.35–57**：pragma、Vector Add/MatMul、copyin/copyout、Compiler-managed Kernel/Data Transfer、Parallel/Loop、Gang/Worker、Kernels Construct。
- **OpenMP pp.60–70**：共享内存多线程、parallel/parallel for、shared/private/firstprivate/lastprivate、barrier/critical/single、API 与编译。
- **Multi-GPU pp.72–88**：cudaSetDevice、Device-local Host Thread state、Device Memory、Unified Memory、Peer Transfer、Peer Access。
- **Multi-GPU pp.89–100**：Batch vs Cooperative patterns、OpenMP host threads + CUDA streams、Cooperative Groups Multi-Device launch。
- **MPI pp.103–130、147**：Process/Rank/Communicator、MPI_Init/Send/Recv/Barrier、Vector Addition、Stencil decomposition、Collectives。
- **MPI + CUDA pp.131–146**：3D Stencil Z-axis domain decomposition、Halo/Ghost exchange、MPI_Sendrecv、CUDA Streams 与 D2H/H2D 数据路径。

### 18.2 四种模型的核心差异

| 模型 | 并行单位 | 内存/通信抽象 | 课堂重点 |
|---|---|---|---|
| OpenCL | Work-item / Work-group | Global/Constant/Local/Private；Work-group 内 barrier | NDRange 与显式 Host API |
| OpenACC | Gang / Worker | Compiler-managed data movement；课件称不暴露线程间同步 | pragma、Parallel/Kernels、copyin/copyout |
| OpenMP | Thread / Team | 单机共享内存 | parallel、parallel for、变量作用域与同步 |
| MPI | Process / Rank | 分布式进程本地内存，消息传递 | Send/Recv、Barrier、Collectives、Domain Decomposition |

OpenCL 概念映射（周07 p.7）：NDRange≈CUDA Grid，Work-group≈Block，Work-item≈Thread；但不要把所有 API 细节视为一一相同。

### 18.3 Multi-GPU 与 MPI+CUDA 的边界

- 周07 pp.72–100 的“Multi-GPU: OpenMP”是 Host OpenMP Threads 分别调用 cudaSetDevice、创建 Streams 并启动 CUDA Kernel；不是 OpenMP target offload。
- cudaSetDevice 对当前 Host Thread 生效，不替其他 Host Threads 设置 Device。
- Batch Processing 将独立任务分配给不同 GPU；Cooperative Pattern 需要跨设备协作/同步。
- Cooperative Multi-Device Launch 是特殊 CUDA Cooperative Groups 机制；课件列出相同 Compute Capability、CC≥6、同一 Kernel、-rdc=true、禁用 MPS 和检查设备属性等条件。这些不是普通 Multi-GPU Kernel launch 的通用要求。
- MPI+CUDA 课件详细示例使用 Host Buffers：Device D2H → MPI_Sendrecv → H2D；未证明采用 GPU-aware MPI 或直接传递 Device Pointer。

### 18.4 MPI Stencil 与 Halo

- 周07 p.132：3D Volume 沿 Z 轴分区，Stencil 存在邻域依赖。
- pp.134–137：Server 分发包含边界重叠数据的子域，Compute Process 收到后复制到 Device。
- pp.139–145：分配 Host Halo Buffers 和 CUDA Streams，先算边界/内部区域，使用 MPI_Sendrecv 与左右邻居交换 Halo，再将 Halo 拷回 Device。
- p.147 列出 Collective Communication：Barrier、Broadcast、Reduce、Gather、Scatter。

### 18.5 考试相关性与证据边界

上述模型均由周07.pdf 直接覆盖，考试相关性高；但当前未发现教师明确写明某个 OpenCL/OpenACC/OpenMP/MPI API 或 Multi-GPU Cooperative Launch 条件“期末必考”。目前唯一直接期末题型提示仍是 NutShellGPUbackend GuidanceHW2Basic.md §4.1 的 4-lane SIMT 手算题。

知识笔记：[parallel_programming_models_opencl_openacc_openmp_mpi.md](knowledge/parallel_programming_models_opencl_openacc_openmp_mpi.md) v0.1。
