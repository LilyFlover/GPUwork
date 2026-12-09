# 任务书：GPU 期末考试离线 AI 与速查知识库

- Task ID：GPU-EXAM-KB-2026
- 日期：2026-12-05（Asia/Shanghai）
- Owner：用户
- Orchestrator / 资料研究：ChatGPT
- Engineering / 可复现工具：Codex（仅在用户要求后执行）
- 状态：10 份知识笔记、10 道 GENERATED 样板及三轮评测表已建立；2026-12-09 完成本地教师 PDF 语料包 v0.1.0（9 份课程 PDF、1,308 页、逐页文本、SQLite/JSONL 搜索）。教师原题/标准答案仍缺。Bionic Library 已识别 Qwen3.5-4B Q4_K_M，CUDA llama.cpp 2.86.0 已选；首次加载、推理与文档导入待本机测试。

## 1. 目标

为《GPU 架构与编程》期末考试建立一个本地、离线可用的 AI 检索与速查系统。以教师课程大纲为主线，结合课堂讲义、教材、官方文档和论文补全知识。不要把系统缩减为某一章 PPT 的搜索器，也不要无边界扩张为 GPU 百科。

## 2. 已知约束

### 考试规则

- 课程大纲 PDF 第 18–19 页：第 16 周考试，线下纸质试卷、开卷；期末考试占总评 30%。
- 用户转述教师补充要求：考试期间禁止联网，允许本地 AI，并可携带电脑。
- 口头补充要求与 PDF 明文分开标记。

### 硬件与软件

- 笔记本：Ryzen 7 5800H，约 14 GB 系统内存；此前硬件记录为 NVIDIA RTX 3060 Laptop GPU、6 GB GDDR6。当前驱动与实际可用显存待本机用 nvidia-smi 复核。
- 不依赖 H20。
- 首选运行软件：用户已下载 LM Studio Bionic；必须使用 Local 模式。模型不限定 Qwen，候选包括 Qwen3.5-4B、Google Gemma 4 E4B-it、Microsoft Phi-4-mini-instruct；按同一题集实测决定。传统 LM Studio 可作为需要更细粒度运行参数或文档 RAG 时的并行备选。
- 首轮部署选择：按用户当前决定，先部署 Qwen3.5-4B Q4_K_M 作为本地模型样板，不代表最终模型家族已定。后续仍可与 Microsoft Phi-4-mini-instruct、Google Gemma 4 E4B-it 做同题对照；Qwen3.5-9B 暂缓。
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
- 搭建本地资料检索和 Bionic Local 模型调用样板。
- 断网、重启后的离线验收。

### Out of Scope（本阶段）

- 训练或微调模型。
- 教师 RTL/模拟器实现正确性审查、修复教师 GPU 代码或调试工程项目；这些不是期末复习交付物。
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

每道题标记来源：TEACHER、STUDENT_PROJECT、TEXTBOOK、OFFICIAL、RESEARCH 或 GENERATED。往届学生项目题库不得冒充教师原题；教师题与学生题库/自拟题分开统计。

## 5. 执行阶段与验收

### Phase 0 — 课程范围与资料盘点

状态：**当前上传批次已完成；后续有新材料时增量更新**。

- 读取课程大纲，确认周次、考试形式和知识域。
- 盘点当前 10 份 PDF 附件：9 份 GPU 课程相关讲义、1 份不相关文件。
- 识别 9 份课程相关讲义，共 1,308 个 PDF 物理页。
- 建立本地原始讲义语料包 v0.1.0：逐页文本、SQLite/JSONL 搜索和页码主索引。
- 列出缺失讲义与教师习题。

验收：SYLLABUS_MATRIX.md、MATERIALS_INVENTORY.md 和本地离线语料包可供用户复核；教师 PDF 二进制未提交 GitHub。

### Phase 1 — 外部参考资料登记

状态：**已完成初版，后续持续补充**。

- 先登记 GPU 架构教材、PMPP、CUDA 官方指南。
- 补充 Triton、TileLang、cuTile、CANN 官方资料。
- 选择少量代表性论文解释 LLM GPU 算子。

验收：SOURCE_REGISTER.md 对每类课程知识域有可靠入口；关键结论可追溯。

### Phase 2 — 知识库与速查资料

状态：**进行中**（已建立 10 份知识笔记：原有 7 份 + knowledge/triton_tilelang_cutile.md v0.1、cann_ascend_c.md v0.1、llm_gpu_programming_flashattention.md v0.1）。

- 按课程知识域整理短笔记，不照搬讲义。
- 关键概念包括定义、机制、适用条件、公式/伪代码、典型误区。
- 保留教师讲义页码和外部资料章节。
- 课堂简化模型与现代硬件实现出现差异时，显式说明。
- 内容稳定后，生成一份可 Ctrl+F 的 PDF 速查册，包含自写知识摘要、页码索引、公式和题目；原始教师 PDF 继续作为独立兜底，不整本复制到 GitHub。

验收：大纲中每个知识域均有覆盖状态；每条关键知识点至少有一个可信来源。

### Phase 3 — 10 道测试题与独立答案

状态：**GENERATED 样板已建立，教师原题待补充**。

- 优先从教师习题中选择 10 道有标准答案的题（当前尚未取得独立教师习题集）。
- 已先建立 10 道跨知识域 GENERATED 样板题，题干位于 questions/，答案独立保存在 answer_key_private/，不喂给模型。
- 教师答案只进入 answer_key_private/，不喂给模型；后续取得教师原题后替换/扩展 GENERATED 题并保留来源标签。
- 题目覆盖多个大纲知识域，不把 10 道题全部集中在访存合并。
- 对计算题保留题目条件、单位、推导过程和判分点。

验收：题集和独立答案已建立；三种模型测试尚未执行。模型只能看到题干及学习资料；人工评分使用独立答案文件。

### Phase 3A — 公开历年资料与学生题库筛选

状态：**首轮公开检索完成；未找到可核验完整历年原卷；找到一条教师明确考试提示和一个往届学生问答项目。**

- 教师明确提示：NutShellGPUbackend / GuidanceHW2Basic.md §4.1 提到期末 4-Lane SIMT 手算题；对应 NutShellGPU 03 册 §4.7 提供教学模拟器中的 4-lane 嵌套分支示例。它是练习依据，不是完整原题。
- 2025 秋季学生项目 GPU-Tutor 提供 8,140 条处理后 Q&A 记录和多组自建评测题；全部先标记 STUDENT_PROJECT，经过课程范围筛选、事实核验和去重后再选择性导入。
- 尚无可核验的公开期末试卷、教师答案或评分标准；若后续取得，单独归档并核实年份/版本。
- 详细检索结果：[PUBLIC_EXAM_RESOURCE_REVIEW.md](PUBLIC_EXAM_RESOURCE_REVIEW.md)。

验收：教师提示、往届学生题库、通用生成题的来源边界明确；不将学生项目评测数据冒充教师原题。

### Phase 4 — 本地 AI 小样板

状态：**模型已识别，CUDA Runtime 已选择，等待首次本机加载和推理**。

- 在 Windows 笔记本上先使用 LM Studio Bionic 的 Local 模型功能；若页码检索或低层参数控制不足，再评估传统 LM Studio 或自建本地 RAG。
- 跨厂商首轮候选：Qwen3.5-4B Q4_K_M（约2.7–2.8GB）、Microsoft Phi-4-mini-instruct Q4_K_M（约2.5GB）；若内存允许再测 Google Gemma 4 E4B-it Q4_K_M（约5.2–5.4GB，8B总参数，预计混合加载）。Qwen3.5-9B 暂缓。所有模型均尚未在本机实测。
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

1. **本机模型首测：**Bionic Library 已识别 GGUF，Runtime 已选 CUDA llama.cpp 2.86.0。新会话选择 Local → Qwen3.5 4B，首轮 Context 设为 4K（若可配置），记录完整加载/推理结果。
2. **资料检索首测：**先在 Windows 解压本地语料包，运行 `python tools\\search_kb.py "访存合并"`；再尝试仅向 Bionic 导入 `bionic_import/周05.txt`，核验是否能保留 `PDF PAGE` 页码标记。Bionic 导入尚未验证，不能预先宣称成功。
3. **确定主检索入口：**若 Bionic 能稳定引用页码，再导入其余 TXT；若不稳定，考试时使用随包提供的离线搜索工具定位 PDF 页，再把相关片段交给 Local Qwen。
4. **增量补充知识来源：**将 GitHub 现有 10 份知识笔记与精选教师公开 Gitee 规格/指导文档纳入本地包，严格排除 `answer_key_private/`、`evaluation/` 和评测题集。
5. **机器评测与断网验收：**模型和语料链路稳定后再跑既有 10 题作为机器回归测试，最后断网重启验证；这不是要求用户先进行课程刷题。
6. **持续补资料：**取得缺失教师讲义、教师习题和总复习资料后增量整理。

教师 RTL/模拟器代码审查仅作为历史资料留档，不再列为当前工作；考试复习不修复教师工程代码。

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
- 教师公开资料与课堂页码映射首轮完成，详见 TEACHER_NOTES_EXAM_MAP.md v0.8 §8–18；十份考试知识笔记见 knowledge/README.md。教师 Gitee 代码审查历史记录不属于当前考试交付，不再安排 RTL/FuncSim/CycleSim 追查或修复。

当前优先下一步：

1. Bionic Library 已识别 Qwen3.5 4B / GGUF / Q4_K_M / 2.71 GB，Runtime 选中 CUDA llama.cpp (Windows) 2.86.0。详见 [本机交接](../coordination/outbox/20261206-bionic-local-gguf-discovery.md)。
2. 在 Bionic 的 Local 会话首次加载并回答样板 Q04。如遇加载故障，保留完整错误；CUDA 驱动兼容故障可考虑 Vulkan。
3. 基础推理通过后，用一份知识笔记和一份课程 PDF 核对页码引用；随后进行 10 题 Bare / Manual-page / Auto-RAG 三轮评测及断网重启验收。独立答案用于人工评分。
4. 增量收集缺失教师讲义、习题和总复习资料。

进度以 [PROGRESS.md](PROGRESS.md) 为准；每次用户发起本项目工作时更新。

## 12. GENERATED 样板题与独立评分答案

- 题目：[questions/SAMPLE_10Q_v0.1.md](questions/SAMPLE_10Q_v0.1.md)，10题、10个知识域、全部标记 GENERATED。
- 独立答案：[answer_key_private/SAMPLE_10Q_ANSWER_KEY_v0.1.md](answer_key_private/SAMPLE_10Q_ANSWER_KEY_v0.1.md)，只用于人工评分，不得进入模型语料。
- 评测表：[evaluation/SAMPLE_10Q_SCORECARD_v0.1.md](evaluation/SAMPLE_10Q_SCORECARD_v0.1.md)，规定 Bare / Manual-page / Auto-RAG 三轮对照。
- 语料防火墙：[MODEL_CORPUS_POLICY.md](MODEL_CORPUS_POLICY.md)，明确排除 answer_key_private/ 与 evaluation/。

## 13. 本地模型候选与启动顺序

- 首测：LM Studio Bionic Local + Qwen3.5-4B Q4_K_M（LM Studio Community GGUF，2.71GB，固定 revision e52a809；已见于本机，哈希待验）。
- 对照：Qwen3-4B-Instruct-2507 Q4_K_M（约 2.5 GB）。
- 模型文件大小不等于运行时内存；先从 4K Context 开始，基础问答稳定后再测试 8K，并实测 RAM/VRAM/延迟。
- Bionic 模型搜索/下载与 Runtime 下载需要网络；考试时只使用 Local 模型，不能选择 Cloud / Remote。模型、Runtime 和资料准备齐全后，再验证断网运行。
- 具体步骤见 [LOCAL_MODEL_QUICKSTART.md](LOCAL_MODEL_QUICKSTART.md)。


### 网络状态澄清（2026-12-05）
- 用户的浏览器可以打开 Hugging Face 与 LM Studio，当前没有证据证明香港 IP 被 Bionic 地区封锁。
- Hugging Face 模型文件会重定向到独立 Xet/CDN 域名；主页可打开不等于模型大文件下载链路可达。
- 首轮先浏览器直下固定 revision 的 Qwen3.5-4B GGUF，再校验文件哈希、检查 Bionic Library；Runtime 仍单独安装。


## 2026-12-09 执行更新：本地教师 PDF 语料包 v0.1.0

- 本地交付包：`GPU_Exam_Knowledge_Base_2026-12-09.zip`，36,188,714 bytes，SHA256 `9027d7f75a4d702f660abb3812ee9ac03cfa47556976bdd7383dd990c09916fa`。
- 纳入 9 份 GPU 课程讲义、1,308 页；排除 1 份具身智能背景文件。PDF 原件副本 9/9 与当前 Project 上传件 SHA256 一致。
- 逐页文本、JSONL、SQLite FTS5 trigram 索引、离线搜索工具和主索引已建立；中文/英文关键词与 JSONL fallback 冒烟测试通过。
- `11周2.pdf` 原件为 347 页；新增 `13、14周.pdf` 是 GPU 架构简介（四）/一级存储结构，不是 NVIDIA 大模型 GPU 编程讲义。
- 纯文本不能覆盖图表/公式截图；Bionic 文档导入、Qwen 首次 Local 推理和断网验收仍待用户本机验证。
- 构建报告：[2026-12-09 local corpus build](../coordination/outbox/20261209-gpu-exam-local-corpus-build.md)。
