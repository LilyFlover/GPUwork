# GPU 期末离线 AI 知识库 — 进度看板

- Task ID：GPU-EXAM-KB-2026
- Owner：用户
- 最近更新：2026-12-05（Asia/Shanghai）
- 进度口径：只记录有文件或测试证据的完成项；不以主观百分比代替验收。

## 当前总览

**状态：10题知识样板与本地模型部署准备已完成；下一步在 Windows 笔记本安装 LM Studio 并开始模型/RAG 实测。**

| 阶段 | 状态 | 当前证据 / 下一步 |
|---|---|---|
| Phase 0 课程范围与材料盘点 | 已完成初版 | SYLLABUS_MATRIX.md、MATERIALS_INVENTORY.md；仍有讲义/教师习题缺口 |
| Phase 1 外部资料登记 | 持续补充 | SOURCE_REGISTER.md、REPOSITORY_REGISTER.md；Gitee 教师文档与关键 RTL 教学注释首轮已读 |
| Phase 1A 教师资料与课堂页码映射 | 首轮完成（归档） | TEACHER_NOTES_EXAM_MAP.md v0.8；用于考试知识点定位。教师 RTL/模拟器代码审查不再是当前工作。 |
| Phase 2 知识笔记 | 进行中 | 已有 10 份知识笔记：原有 7 份 + Triton/TileLang/cuTile、CANN/Ascend C、LLM/FlashAttention；缺失教师讲义继续标注为外部补充 |
| Phase 3 十道测试题与独立答案 | 样板已建立 | 10道 GENERATED 题、独立评分答案、三轮评测表已提交；教师原题/标准答案尚未取得，答案文件已从模型语料排除 |
| Phase 4 LM Studio 本地模型样板 | 待本机启动 | Qwen3.5-4B Q4_K_M（约2.71GB）首测；Qwen3-4B-Instruct-2507 Q4_K_M（约2.5GB）对照；尚未下载/实测 |
| Phase 5 断网重启验收 | 未开始 | 需要模型、Embedding、Runtime、语料索引全部本地化后验收 |

## 本轮完成（2026-12-05）

- 纠正项目方向：当前工作聚焦期末复习、题库和本地模型；停止继续追查教师 RTL/FuncSim/CycleSim 实现问题。SIMT 笔记 v0.3 已移除代码审查内容，只保留考试概念与手算规则。
- 新建 Triton/TileLang/cuTile、CANN/Ascend C、LLM/FlashAttention 三份知识笔记 v0.1；周08.pdf pp.12–21、23–33、44–51、104–116 已映射；CANN 与第13–14周缺失部分以官方文档/论文补充并标注非教师讲义。
- 建立 questions/SAMPLE_10Q_v0.1.md：10道跨知识域 GENERATED 练习题，不冒充教师原题。
- 建立 answer_key_private/SAMPLE_10Q_ANSWER_KEY_v0.1.md、evaluation/SAMPLE_10Q_SCORECARD_v0.1.md 和 MODEL_CORPUS_POLICY.md；答案与评测文件明确排除模型语料。
- 在线核对模型目录：Qwen3.5-4B Q4_K_M 约2.71GB；Qwen3-4B-Instruct-2507 Q4_K_M 约2.5GB。LM Studio 与本地 RAG 的离线能力已查阅官方说明；尚未在用户笔记本下载或运行。
- 新建 GPU 总体架构/NoC/L2/DRAM 知识笔记 v0.1：对应周07.pdf pp.4–147，覆盖 Work-item/Group、Gang/Worker、OpenMP shared-memory、MPI Rank/Send/Recv/Barrier、Multi-GPU Peer Access/Cooperative Groups 和 MPI+CUDA Halo Exchange。
- 教师映射文档升级到 TEACHER_NOTES_EXAM_MAP.md v0.8，新增 §18；同步更新 SYLLABUS_MATRIX、MATERIALS_INVENTORY、knowledge/README。
- 新建 GPU 总体架构/NoC/L2/DRAM 知识笔记 v0.1：对应 02周大纲、03周总体架构/缓存页、周05 DRAM 页及 NutShellGPU 00/04 册；明确区分课堂概览与 Gitee 规格细节。
- 新建 CUDA 索引/同步/Tiled Patterns 知识笔记 v0.1：对应 04周 Grid/Block/Thread、Row-major、Shared/Barrier、Tiled MatMul、任意尺寸边界处理，以及周05 Warp 线性化、Stencil/Convolution、Pitch 和数据复用。
- 教师映射文档升级到 TEACHER_NOTES_EXAM_MAP.md v0.7，新增 §16–17；同步更新 SYLLABUS_MATRIX、MATERIALS_INVENTORY、knowledge/README。
- Warp Scheduling / Scoreboard / Operand Collector / Replay 知识笔记 v0.1 已建立，覆盖 03周与 9-10周的课堂页码及 NutShellGPU 03 册 §§5–8。
- 访存合并知识笔记升级到 v0.2：补入 NutShellGPU 04 册 §3、HW1 §4.4/§4.7、NVIDIA 现代事务口径和 co 维度映射歧义。
- 新建 Shared Memory Bank Conflict 笔记 v0.1：补入 03周 PDF pp.96–98、NutShellGPU 04 册 §2 和官方 broadcast 规则；记录课堂 p.97 同址文字冲突。
- 新建 Warp Scheduling / Scoreboard / Operand Collector 笔记 v0.1：补入 03周 pp.39–55、9-10周 pp.66–75、91–104、106–117、141–145、163、182–190；记录课堂与 Gitee Collector Unit 数量差异。

- 检查教师 Gitee 的 NutShellGPU 和 NutShellGPUbackend 仓库入口及主要教学文档。
- 确认 HW2 指引有一条直接考试提示：4-lane SIMT 宽度与期末 4-lane 手算题同构。
- 将该提示与 NutShellGPU 03 册的 4-lane 嵌套分支/SIMT Stack 示例关联。
- 初步提取线程层次、线性索引、同步边界、Warp 调度、Scoreboard、Operand Collector、Coalescing 和 Shared Bank Conflict。
- 区分 HW1/HW2 作业要求与期末明确提示；未把作业参数自动标成考试参数。
- 识别【F】是功能模拟器语义标记，不是考试重点标记。
- 识别 GPU加速实施手册.md 自身标记为教师/助教内部资料，决定不导入学生考试语料。
- 记录 NutShellGPU 项目简介“八册”与 README/实际目录“00–10 共 11 册”的不一致。

## 当前下一步（建议执行顺序）

1. 用户在 Windows 笔记本安装 LM Studio，下载 Qwen3.5-4B Q4_K_M 与 Runtime，先以 8K Context 验证基础对话。
2. 用一份知识笔记和一份课程 PDF 测试内置文档问答，核对文件名、页码与检索质量；页码不稳定时再开发自有本地索引。
3. 使用 10 道 GENERATED 样板题完成 Bare / Manual-page / Auto-RAG 三轮评测；答案文件不进入模型语料。
4. 如首测资源或效果不理想，再下载 Qwen3-4B-Instruct-2507 Q4_K_M 做对照。
5. 继续收集 CUDA 第五课、CANN/大模型教师讲义、第15周总复习和教师习题；不阻塞首轮部署。



## 课堂 PPT 页码映射与 4-lane 专题（2026-12-05）

- 通过 Project Sources 重新读取并定位：
  - 03周.pdf pp.36–48：SIMT 核与 Per-Warp Reconvergence Stack；pp.46–47 的 T1–T4、PC/RPC/Active Mask 图示。
  - 9-10周.pdf pp.20–25：SIMT Stack、嵌套 CUDA C/PTX 示例、SIMT Stack operation、reconvergence point 与 IPDOM。
  - 周05.pdf pp.4–10：Warp 调度单位、Warp 内 SIMD 执行、Control Divergence 定义与示例。
  - 11周2.pdf p.26：per-warp SIMT Stack 的隐式同步/线程合并作用（研究方向背景）。
- 这些课堂例子与 Gitee 03 册 §4.7 的 A/B/F/C/D/E/G mask 路径不是同一组例子；不要混为一谈。
- 新建 knowledge/simt_branch_reconvergence_4lane.md v0.1：完成规格驱动的符号化推演、popcount 顺序、E/G 两级 join、R1/R2 答题模板与自测。
- 新发现的代码核查项：RTL op_advance 未显式实现 03 册 R2；C++/RTL 嵌套 SSY 的下层 nextpc 更新细节待确认；t_diverge.cpp 的嵌套测试在错误时也可通过。均为静态审阅结果，未运行/未修复。
- 下一步先把这些规格—实现差异核查清楚，再决定是否设计一个可执行的独立 4-lane 回归用例；未经授权不运行/修改教师仓库代码。

## 更新规则

- 用户每次发起本项目的新任务、上传新材料或要求检查进度时，更新本看板、任务书和 CHATGPT_LATEST.md。
- 每条新资料记录来源、版本/commit、访问日期、文件路径、页码/章节和 SHA256（能取得时）。
- 不进行未经要求的后台轮询；上游仓库变化在用户要求检查或开展下一轮审阅时核对。
- 原始资料、教师答案、学生知识笔记和模型索引分开管理；任何新增资料不得覆盖原始文件。

### 第二轮已读的关键 RTL 教学注释

- simt_stack.sv：IPDOM/post-dominator、SSY、分支路径串行执行、路径重排、嵌套再收敛与 pre-Volta SIMT deadlock。
- scoreboard.sv：追踪未完成目的寄存器，depvec==0 才可 issue；4 项/warp 与该模型 SP 4-cycle 延迟窗口的解释。
- operand_collector.sv：4-bank/8 collector 设计动机；寄存器 bank 冲突由 collector 延迟吸收，而 LSU 访存资源问题用 replay，其他 Warp 可继续。
- nsm.sv：明确标注教学 RTL 简化项（单 Warp 串行、无跨 Warp RR、BRA 不模拟分歧、L1D 未驱动等），不可当成完整架构行为。
- l1d.sv：accept/replay/miss 三态、非停滞接口、L1D 跨 NSM 一致性限制。
- dram_ctrl.sv：FR-FCFS、row hit 优先、Bank 状态和总线共享。
- PROGRAMMING_GUIDE.md：补充教材第 1/3/4 章交叉引用及 exec_mask = tos.mask & guard_mask & lane_valid 公式。
- 详细记录见 TEACHER_NOTES_EXAM_MAP.md §8–10。

### FuncSim / CycleSim 交叉核对（静态）

- CycleSim 复用 FuncSim 维护架构状态；writeback_tick 通过 func.execute_inst 提交指令功能语义，因此不是独立 SIMT Stack 参考实现。
- t_diverge.cpp 的 test_nested_divergence 在外层 equal-popcount 分支后先走 taken 奇数路径；偶数路径在 PC 0x40 执行内层 SSY，内层 join PC 0x60 再跳至 0x78。
- FuncSim OP_SSY 未显式更新下层偶数路径帧的 nextpc；R2 弹出内层帧后，静态追踪显示下层帧可能仍指向 0x40，导致再次执行 SSY。
- 以上是源码静态疑点，没有运行项目、没有观察到运行时错误；现有嵌套测试在 sync 错误时也可通过，不能作为成功执行证据。
- 详细证据见 knowledge/simt_branch_reconvergence_4lane.md §8.6–8.7。

### Coalescing 与 Shared Bank Conflict（2026-12-05）

- 周05.pdf pp.32–40 已定位 Global Memory Coalescing 的 Burst Section、coalesced/uncoalesced、Lane 索引和矩阵乘法访问例子。
- 03周.pdf pp.96–98 已定位 Shared Memory Bank 课堂讲解；pp.53–55 是 Register File Bank/Operand Collector，单独分类。
- NutShellGPU 04 册 §2/§3 给出 32-bank/32-bit bank 映射、32B sector/128B line 访问规范化。
- 记录两处来源差异：03周 p.97 的同址 bank conflict 文字与 Gitee 04 册/NVIDIA broadcast 规则不一致；HW1 §4.7 “按 co 维度相邻”与 §4.4 参考 NCHW/OIHW Kernel 的 ox-fastest 映射不完全一致。
- 新建/更新知识笔记：memory_coalescing.md v0.2、shared_memory_bank_conflict.md v0.1。
- 尚无直接证据表明 Coalescing 或 Shared Bank Conflict 被教师单独标为期末必考；当前优先级为基于课堂覆盖和大纲的高相关性推断。

### Warp Scheduling / Scoreboard / Operand Collector / Replay（2026-12-05）

- 03周.pdf pp.39–44：取址、译码、I-Buffer、发射与 Round-Robin Priority；pp.49–50 Scoreboard；pp.53–55 Operand Collector/RF Bank。
- 9-10周.pdf pp.66–75 Warp Scheduling/延迟隐藏；pp.91–104 Two-Loop/Scoreboard；pp.106–117、141–145、163 Three-Loop/Operand Collector；pp.182–190 Instruction Replay。
- NutShellGPU 03 册 §5–8 已对应核对：Warp 发射资格与 RR、每 Warp 4 项 depvec scoreboard、4 RF banks + 8 Collector Units、RF bank conflict delay 不触发 LSU replay。
- 记录课堂 p.53 的 4 Collector Units 与 Gitee 规格/RTL 的 8 Collector Units 差异；同时保留 nsm.sv 顶层 RTL 的简化边界。
- 新建 knowledge/warp_scheduler_scoreboard_operand_collector.md v0.1；尚未发现直接期末必考声明，考试相关性为基于课堂覆盖和大纲的高优先级推断。

### GPU 总体架构 / NoC / L2 / DRAM（2026-12-05）

- 02周-2026秋.pdf pp.5–6 明确第 3–6 周包含 GPU 总体架构、SIMT 核、NoC、L2 与访存系统。
- 03周.pdf pp.8–9、34–37、94–103 对应总体架构、SIMT Core/Cache/NoC、存储类型和 CTA 调度；周05.pdf pp.24–30 对应 DRAM Core Array、Burst、Banking 和 off-chip subsystem。
- NutShellGPU 00 册 §§2–4.4、04 册 §§7–9、11–12 补充了该教学模型的 NoC crossbar/VC、MP/L2 slices、地址 hash、FR-FCFS 和 GDDR5 时序。
- 新建 knowledge/gpu_overview_noc_l2_dram.md v0.1。明确 NutShellGPU 为 Fermi/Kepler 时代教科书基线；课堂 PPT 没有逐项展开 NoC packet/VC 与 L2 内部参数。

### CUDA 索引 / 同步 / Tiled Patterns（2026-12-05）

- 04周.pdf pp.24–28、48–52、82–86、107、114–116、120–133：Host/Device、索引、Row-major、存储范围、__syncthreads、Tiled MatMul 和任意尺寸边界。
- 周05.pdf pp.4–6、44–64、68–73、79–88：Warp 线性化、Convolution/Ghost、Tiled Convolution、Pitch/Constant Mask 和数据复用估算。
- NutShellGPU 01 册 §§1–3、7 补充精确 3D 线程线性化、BAR.SYNC、MEMBAR 与 Atomic 语义。
- 新建 knowledge/cuda_indexing_sync_tiled_patterns.md v0.1；复核 04周 p.131：文本提取显示右花括号先于 __syncthreads()，屏障位于输出条件之外；与 p.107 全 Block barrier 规则一致。


### OpenCL / OpenACC / OpenMP / MPI / Multi-GPU（2026-12-05）

- 周07.pdf pp.4–33：OpenCL NDRange/Work-group/Work-item、四类 Device Memory、Context/Queue/Buffer/Kernel/Host Transfer。
- 周07.pdf pp.35–57：OpenACC pragmas、copyin/copyout、parallel/kernels、Gang/Worker。
- 周07.pdf pp.60–70：OpenMP shared-memory threads、parallel/parallel for、数据作用域与同步。
- 周07.pdf pp.72–100：Multi-GPU CUDA Host API、Peer Access、OpenMP Host Threads + Streams、Cooperative Multi-Device Launch。
- 周07.pdf pp.103–130、147：MPI Process/Rank/Communicator、Send/Recv/Barrier、Vector Addition、Collectives、Stencil decomposition。
- 周07.pdf pp.131–146：MPI+CUDA Host staging、Halo exchange、MPI_Sendrecv 与 CUDA Streams。
- 新建 knowledge/parallel_programming_models_opencl_openacc_openmp_mpi.md v0.1；明确区分 OpenMP 单机线程模型、MPI 分布式进程模型、OpenMP 管理 Multi-GPU 与 MPI+CUDA。


### 本轮题库与模型准备（2026-12-05）

- 新增知识笔记：Triton/TileLang/cuTile、CANN/Ascend C、LLM/FlashAttention，知识笔记总数 10。
- 题库样板：10题，覆盖 GPU 架构、4-lane SIMT、Scheduler/Scoreboard、Coalescing、Shared Bank、CUDA Tiling/Sync、OpenCL/OpenACC/OpenMP/MPI、Triton、Tile/CANN、FlashAttention。
- 题目均标记 GENERATED；没有把自拟题写成教师原题。
- 独立答案和评测表已建立，语料 allowlist 明确排除 answer_key_private/ 与 evaluation/。
- 模型候选已在线核对，但没有本地运行证据；下一步需要用户 Windows 本机安装 LM Studio。
