# 任务书：GPU 期末考试离线 AI 与速查知识库

- Task ID：GPU-EXAM-KB-2026
- 日期：2026-12-05（Asia/Shanghai）
- Owner：用户
- Orchestrator / 资料研究：ChatGPT
- Engineering / 可复现工具：Codex（仅在用户要求后执行）
- 状态：资料盘点与范围初始化完成；已建立 7 份知识笔记（Memory Coalescing v0.2、Shared Bank v0.1、4-lane SIMT v0.2、Scheduler/Scoreboard/Collector v0.1、GPU Overview/NoC/L2/DRAM v0.1、CUDA Indexing/Sync/Tile v0.1、OpenCL/OpenACC/OpenMP/MPI/Multi-GPU v0.1）；教师文档/关键 RTL/课堂页码映射 v0.8 首轮完成；嵌套 SSY/RTL R2 独立复核、教师习题整理、题库和本地模型尚未完成

## 1. 目标

为《GPU 架构与编程》期末考试建立一个本地、离线可用的 AI 检索与速查系统。以教师课程大纲为主线，结合课堂讲义、教材、官方文档和论文补全知识。不要把系统缩减为某一章 PPT 的搜索器，也不要无边界扩张为 GPU 百科。

## 2. 已知约束

### 考试规则

- 课程大纲 PDF 第 18–19 页：第 16 周考试，线下纸质试卷、开卷；期末考试占总评 30%。
- 用户转述教师补充要求：考试期间禁止联网，允许本地 AI，并可携带电脑。
- 口头补充要求与 PDF 明文分开标记。

### 硬件与软件

- 笔记本：Ryzen 7 5800H，约 14 GB 内存。
- 不依赖 H20。
- 首选：LM Studio + Qwen3.5-4B 4-bit。
- 对照/备选：Qwen3-4B 文本版。
- 上述模型与量化组合尚未在本机验证。

### 方法约束

- 不训练、不微调模型。
- 不先开发复杂界面。
- 先做小样板：知识检索、回答引用、题目测试、断网重启。
- 考试期间不得依赖互联网、云端 API 或在线搜索。
- 模型语料与评分答案严格分离。

## 3. 任务范围

### In Scope

- 课程大纲拆解和知识域映射。
- 课堂 PDF 的内容索引、页码索引和知识点整理。
- 根据大纲搜索教材、官方文档、标准和高质量论文。
- 建立 10 道测试题及独立参考答案。
- 搭建本地资料检索和 LM Studio 模型调用样板。
- 断网、重启后的离线验收。

### Out of Scope（本阶段）

- 训练或微调模型。
- 依赖 H20、学校服务器或云端推理。
- 开发完整 GUI、复杂 Agent 或联网功能。
- 把教师未提供的题目/答案伪装成官方资料。
- 修改 GPUwork 的 MNIST CUDA 源码、模型、数据、推理默认配置或历史实验归档。

## 4. 资料与数据分层

建议目录：

- source_pdfs/：原始讲义和教师资料，只读。
- syllabus/：大纲、考试规则和课程知识地图。
- knowledge/：按知识域整理的自写笔记和速查表。
- questions/：模型可见的题目和题干。
- answer_key_private/：仅用于评分的标准答案/独立参考答案，不进入检索语料。
- evaluation/：测试集、评分记录、模型回答和离线验收结果。

每道题标记来源：TEACHER、TEXTBOOK、OFFICIAL、RESEARCH 或 GENERATED。教师题与自拟题分开统计。

## 5. 执行阶段与验收

### Phase 0 — 课程范围与资料盘点

状态：**已完成初版**。

- 读取课程大纲，确认周次、考试形式和知识域。
- 盘点当前 9 份 PDF。
- 识别 8 份 GPU 课程相关讲义和 1 份不相关文件。
- 列出缺失讲义与教师习题。

验收：SYLLABUS_MATRIX.md 和 MATERIALS_INVENTORY.md 可供用户复核。

### Phase 1 — 外部参考资料登记

状态：**已完成初版，后续持续补充**。

- 先登记 GPU 架构教材、PMPP、CUDA 官方指南。
- 补充 Triton、TileLang、cuTile、CANN 官方资料。
- 选择少量代表性论文解释 LLM GPU 算子。

验收：SOURCE_REGISTER.md 对每类课程知识域有可靠入口；关键结论可追溯。

### Phase 2 — 知识库与速查资料

状态：**进行中**（已建立 7 份知识笔记：knowledge/memory_coalescing.md v0.2；shared_memory_bank_conflict.md v0.1；simt_branch_reconvergence_4lane.md v0.2；warp_scheduler_scoreboard_operand_collector.md v0.1；gpu_overview_noc_l2_dram.md v0.1；cuda_indexing_sync_tiled_patterns.md v0.1；parallel_programming_models_opencl_openacc_openmp_mpi.md v0.1）。

- 按课程知识域整理短笔记，不照搬讲义。
- 关键概念包括定义、机制、适用条件、公式/伪代码、典型误区。
- 保留教师讲义页码和外部资料章节。
- 课堂简化模型与现代硬件实现出现差异时，显式说明。

验收：大纲中每个知识域均有覆盖状态；每条关键知识点至少有一个可信来源。

### Phase 3 — 10 道测试题与独立答案

状态：等待教师习题/答案；可在用户确认后先做自拟题。

- 优先从教师习题中选择 10 道有标准答案的题。
- 教师答案只进入 answer_key_private/，不喂给模型。
- 若缺少教师答案，可自拟题并独立推导参考答案，标注 GENERATED/非官方。
- 题目覆盖多个大纲知识域，不把 10 道题全部集中在访存合并。
- 对计算题保留题目条件、单位、推导过程和判分点。

验收：模型只能看到题干及学习资料；评分程序/人工对照使用独立答案文件。

### Phase 4 — 本地 AI 小样板

状态：未开始。

- 在 Windows 笔记本上使用 LM Studio。
- 先测试 Qwen3.5-4B 4-bit；内存或速度不理想时对照 Qwen3-4B。
- 先用简单本地文档检索，不训练模型、不开发完整界面。
- 回答必须能指出知识来源或文件页码；检索不到时应明确说不知道。
- 记录模型版本、量化、上下文长度、内存峰值、首 token/总延迟和回答质量。

验收：10 道题逐题测试；记录正确性、来源命中和幻觉情况。

### Phase 5 — 断网离线验收

状态：未开始。

- 预先下载并验证模型、软件和资料。
- 断开网络并重启电脑。
- 确认模型加载、资料检索、回答和引用全部可用。
- 检查系统没有隐式联网依赖。
- 保存验收日志和配置快照。

验收：在断网重启后完成完整 10 题测试，记录通过/失败项；不能只以“模型能打开”作为通过。

## 6. 当前缺口与用户可补充材料

优先补充：

1. CUDA 编程第 5 课讲义。
2. 第 11–12 周 CANN 讲义。
3. 第 13–14 周 NVIDIA 大模型 GPU 编程讲义。
4. 第 15 周总复习资料。
5. 教师习题、作业题及标准答案。
6. 历年试卷或题型说明（若有）。

原始 PDF 当前仅在 ChatGPT Project 对话附件中；Codex 云端不能据此假设拥有原文件，也不能访问用户 Windows 本地路径。若要 Codex 直接处理 PDF，请由用户主动上传到 GitHub 的 source_pdfs/ 目录或当前云端工作环境。

## 7. 协作与权限边界

- 用户决定范围、题目选择、模型和本地测试授权。
- ChatGPT 负责课程拆解、资料研究、知识整理、题目设计和结果审查。
- Codex 负责用户明确要求后的工程实现、可复现脚本和测试。
- 本任务不需要 H20；不申请、不假设 SSH/SCP/H20 权限。
- 不修改 MNIST 研究基线和任何受保护实验资产。
- 所有新增资料使用新文件和新目录，不覆盖历史证据。

## 8. 当前下一步

1. 用户有缺失讲义或习题时，直接补充上传；不必等待全部资料齐全。
2. ChatGPT 已建立七份知识笔记并完成 GPU 总体架构/NoC/L2/DRAM、CUDA 索引/同步/Tile、OpenCL/OpenACC/OpenMP/MPI/Multi-GPU 的首轮课堂页码映射；下一步集中独立复核 SIMT 实现问题、澄清来源差异并制作 10 题样板。
3. 在确认题目来源后再冻结 10 题样板；教师答案与模型语料始终分开。
4. 再进行 LM Studio 模型对照和断网重启验收。

本任务书是当前执行范围的事实来源。聊天中的新要求若改变范围，更新任务书并通过 GitHub latest 指针交接。

## 9. 新增资料类型：教师 Gitee 仓库与未来材料

已确认两个教师仓库：

- NutShellGPU：https://gitee.com/gpuap/nutshellgpu
- NutShellGPUbackend：https://gitee.com/gpuap/NutShellGPUbackend

具体用途、依赖、优先导入路径与去重规则见 REPOSITORY_REGISTER.md。后续允许继续增加课程讲义、教师习题、教材章节、官方文档、论文、Gitee/Git 仓库、代码和用户自制笔记。新增来源不改变课程大纲作为主范围的原则。

### 更新本地模型的规则

当前不是训练一个新的基础模型，而是使用预训练 LLM + 本地 RAG。新资料加入后，更新资料解析与 Embedding 索引、知识笔记和回归测试即可；不需要重新训练 Qwen。可调整提示词、分块和检索参数，也可换模型版本。微调/LoRA 技术上可行，但本阶段不推荐。

详见 MODEL_UPDATE_POLICY.md。考试答案始终独立保存，不进入模型语料。

### 安装边界

- 只阅读或索引 Gitee 仓库：不需要安装项目构建依赖；Git 已在用户 Windows 工作流中安装，无需 Gitee 专用客户端。
- 运行 NutShellGPU：Python 3.10+、C++17 编译器；CMake 3.16+ 可选；NumPy 用于 LeNet 示例。普通功能/周期模拟不需要 NVIDIA GPU。
- 运行 NutShellGPUbackend：Docker + 项目匹配的 OpenLane 镜像。用户此前已为 HW2 配置 WSL2/Docker/OpenLane/EDA 工具，不重复安装；如需重跑，先核对镜像 tag 与上游版本。
- 当前考试知识库阶段不运行两个仓库的构建/物理设计流程，不安装 NutCC 的可选 LLVM Clang 18.1.x 依赖。

## 10. 可持续更新与离线冻结

- 原始资料、仓库来源、人工知识笔记和生成的 RAG 索引分层保存。
- 新资料加入后记录来源、版本、日期和 SHA256，再增量索引。
- 更换 Embedding 模型或切分策略时重建向量索引。
- 新资料更新后运行固定回归题，检查来源命中、回答准确性和页码/代码行号。
- 考试前冻结一份可离线运行的资料快照、模型文件、Embedding 模型、Runtime、索引和配置。
- 考试期间不访问 Gitee、Hugging Face、云端 API 或在线向量数据库。

## 11. 教师项目批注与考试相关内容

- 已建立 [TEACHER_NOTES_EXAM_MAP.md](TEACHER_NOTES_EXAM_MAP.md)，区分教师明确考试提示、教学/作业强调、考试相关性推断和工程专属细节。
- 当前最明确的直接考试线索来自 NutShellGPUbackend 的 GuidanceHW2Basic.md §4.1：4-lane SIMT 宽度与期末 4-lane 手算题同构。
- NutShellGPU 03 册 §4.7 提供 4-lane 嵌套分支与 SIMT Stack 示例，可作为该线索的复习材料；尚不能声称它就是期末原题。
- 该 HW2 项目的 SIMT Stack Depth=8 是作业参数，不代表考试题必然使用深度 8。
- 03/04 册的【F】表示功能模拟器语义标记，不是考试重点标记。
- GPU加速实施手册.md 自身标记为教师/助教内部资料，不导入学生考试语料。
- 教师文档与关键 RTL 教学注释、SIMT 课堂 PPT 页码映射首轮完成，详见 TEACHER_NOTES_EXAM_MAP.md v0.8 §8–18；七份知识笔记见 knowledge/README.md。CycleSim 复用 FuncSim，不能当作独立 SIMT Stack 验证；嵌套 SSY 下层 nextpc 仍有静态疑点。其余 RTL、FuncSim/CycleSim 交叉核对、完整提交差异和可见 PR/Issue 评论尚待检查。

当前优先下一步：
1. 对 SIMT 嵌套 SSY/RTL R2 静态疑点做独立复核，明确需要的严格测试断言；未经授权不运行或修改教师代码。
2. 复核并继续标注两处来源差异：03周 p.97 同址 Shared Bank 文字、HW1 §4.7 co 维度建议；04周 p.131 已核对，屏障位于输出有效性 if 之外。
3. 补齐缺失讲义（CUDA 第 5 课）、教师习题/标准答案和总复习材料。
4. 依据现有教师原题先制作 10 题样板；未取得教师原题时使用 GENERATED 标识，答案独立保存。

进度以 [PROGRESS.md](PROGRESS.md) 为准；每次用户发起本项目工作时更新。