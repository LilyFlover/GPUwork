# GPU 期末考试离线 AI 与速查知识库（2026 秋）

**状态：已建立 10 份知识笔记、10 道 GENERATED 样板题和独立评分资料；2026-12-09 完成本地教师 PDF 语料包 v0.1.0（9 份课程讲义、1,308 页、逐页文本与 SQLite/JSONL 离线搜索）。Bionic 文档导入、Qwen 首次推理和断网验收仍待本机测试。**

本目录是《GPU 架构与编程》期末复习的独立工作流。它不属于 GPUwork 的 MNIST CUDA CNN 性能实验，不改变该项目的代码、模型、数据、实验记录或默认配置。

## 目标

建立一个可在考试断网环境使用的本地资料库和 AI 助手：

- 以课程大纲为主线，不局限于课堂 PPT。
- 课堂讲义、教材、官方文档和高质量论文互相补充。
- 每条知识点保留来源、版本、章节或讲义页码。
- 重点形成可快速检索的定义、原理、公式、图示解释、代码模式、典型题型和易错点。
- 准备 10 道小样板题；标准答案独立保存，不进入模型检索语料。
- 不训练模型，不依赖考试期间的互联网，不先做复杂界面。

## 已确认的考试信息

来源：02周-2026秋.pdf，第 18–19 页。

- 考试时间：第 16 周。
- 考试内容：GPU 架构与编程。
- 考试方式：线下、纸质试卷、开卷。
- 期末考试占课程总评 30%。

**用户转述的教师补充要求（与 PDF 明文分开记录）：**

- 考试期间不能联网。
- 允许使用本地 AI。
- 可以携带电脑。

若教师后续通知有变化，以最新教师通知为准。当前上传的课程 PDF 没有写出“允许本地 AI、考试期间禁止联网”这两条；它们来自用户转述，不应伪装成 PDF 原文。

## 本地环境与初步方案

- 笔记本：AMD Ryzen 7 5800H，约 14 GB 内存。
- 不依赖 NVIDIA H20。
- 首选试验：LM Studio Bionic Local + Qwen3.5-4B 4-bit；传统 LM Studio 可作为需要更细粒度参数或 Chat with Documents 时的备选。
- 备选对照：Qwen3-4B 文本版。
- 不做微调或训练；先验证模型加载、资料检索、回答引用和断网运行。
- 模型与量化版本、实际内存占用和速度均尚未在笔记本上验证。

## 资料分层

1. **原始课程资料**：大纲、讲义、教师习题、教师答案、复习提纲。只读保存，不覆盖原件。
2. **扩展参考资料**：教材、厂商官方文档、标准、经典论文。按大纲关联，不无限扩张。
3. **整理后的知识库**：用自己的话归纳知识点，标注来源、页码、版本和适用硬件范围。
4. **练习题与答案**：题目可以进入检索库；参考答案单独保存，只用于评分和对照，不喂给模型。
5. **离线验收记录**：记录模型、量化、提示词、检索配置、回答质量、延迟、内存和断网重启结果。

## 当前资料覆盖

- 当前共检查 10 份上传 PDF：9 份 GPU 课程相关讲义（1,308 页），另有 1 份《01-背景介绍.pdf》为具身智能主题，已隔离。
- 新增《13、14周.pdf》实际为“第十三、十四课：GPU架构简介（四）”，内容涉及一级存储结构、Scratchpad/L1、片上互连、Memory Partition 与 L2；不能把它误认成 NVIDIA 大模型 GPU 编程原版讲义。
- `11周2.pdf` 当前原件实际 347 页（此前清单记为 346 页，已修正）。
- 仍缺 CUDA 编程第 5 课、CANN 课程讲义、NVIDIA 大模型 GPU 编程原版讲义和总复习资料。
- 尚未取得独立的教师习题集或标准答案。
- 现有材料的详细清单见 [MATERIALS_INVENTORY.md](MATERIALS_INVENTORY.md)。
- 本地原始讲义语料包构建报告：[2026-12-09 local corpus build](../coordination/outbox/20261209-gpu-exam-local-corpus-build.md)。
- 大纲与知识点映射见 [SYLLABUS_MATRIX.md](SYLLABUS_MATRIX.md)。
- 外部教材和官方资料见 [SOURCE_REGISTER.md](SOURCE_REGISTER.md)。
- 第一份知识样板见 [knowledge/README.md](knowledge/README.md)。

## 工作原则

- 课程大纲决定范围；课堂 PPT 决定教师讲授口径；官方资料用于校正和补充。
- 清楚区分“教师明确讲授”“官方资料补充”“研究前沿扩展”。
- 不把某一代 GPU 的参数、事务粒度或最佳实践写成所有 GPU 的普遍规律。
- 资料缺失时标为“待取得”，不能臆造教师题目或教师答案。
- 若没有教师标准答案，可另建“自拟练习题 + 独立参考答案”，明确标为非官方。
- 不复制整本书或大段受版权保护内容；以自写摘要、短引用和原始链接为主。
- 原始文件、答案文件和模型语料分开管理。

## 下一步

按 [TASKBOOK.md](TASKBOOK.md) 推进。当前先在 Windows 解压本地语料包，运行 `python tools\\search_kb.py \"访存合并\"` 验证离线页码检索；随后在 Bionic 中仅测试导入 `bionic_import/周05.txt` 是否保留页码。Bionic 文档导入和 Qwen 首次 Local 推理均尚未实测。教师 RTL/模拟器代码审查已停止，不属于当前考试交付目标。

## 教师 Gitee 项目与后续扩展

- 两个教师仓库： [NutShellGPU](https://gitee.com/gpuap/nutshellgpu) 和 [NutShellGPUbackend](https://gitee.com/gpuap/NutShellGPUbackend)。
- 仓库用途、依赖和建议导入范围见 [REPOSITORY_REGISTER.md](REPOSITORY_REGISTER.md)。
- 代码资料导入入口见 [source_repos/README.md](source_repos/README.md)。
- 基础模型与 RAG 更新规则见 [MODEL_UPDATE_POLICY.md](MODEL_UPDATE_POLICY.md)。
- 后续可以持续加入资料并更新检索索引，不需要每次重新训练基础模型。

## 教师项目批注与进度

- 教师 Gitee 文档中明确提到期末 4-lane SIMT 手算题；详细来源与考试相关性判断见 [TEACHER_NOTES_EXAM_MAP.md](TEACHER_NOTES_EXAM_MAP.md)。
- 当前执行状态、未完成项和下一步见 [PROGRESS.md](PROGRESS.md)。
- 关键 RTL 教学注释与课堂页码映射已更新到 v0.8；SIMT 知识笔记已调整为考试复习版本 v0.3，不再包含教师代码实现审查。

- 4-lane SIMT 知识笔记：[knowledge/simt_branch_reconvergence_4lane.md](knowledge/simt_branch_reconvergence_4lane.md)。
- 课堂 PPT 页码和规格/实现差异：[TEACHER_NOTES_EXAM_MAP.md](TEACHER_NOTES_EXAM_MAP.md) §11–18。
- 当前进度：[PROGRESS.md](PROGRESS.md)。

- Memory Coalescing：[knowledge/memory_coalescing.md](knowledge/memory_coalescing.md) v0.2。
- Shared Memory Bank Conflict：[knowledge/shared_memory_bank_conflict.md](knowledge/shared_memory_bank_conflict.md) v0.1。
- 教师来源差异与课堂页码映射：[TEACHER_NOTES_EXAM_MAP.md](TEACHER_NOTES_EXAM_MAP.md) §14。

- Warp Scheduling / Scoreboard / Operand Collector：[knowledge/warp_scheduler_scoreboard_operand_collector.md](knowledge/warp_scheduler_scoreboard_operand_collector.md) v0.1。
- 教师源码、课堂页码和参数差异：[TEACHER_NOTES_EXAM_MAP.md](TEACHER_NOTES_EXAM_MAP.md) §15。

- GPU 总体架构 / NoC / L2 / DRAM：[knowledge/gpu_overview_noc_l2_dram.md](knowledge/gpu_overview_noc_l2_dram.md) v0.1。
- CUDA 索引 / 同步 / Tiled Patterns：[knowledge/cuda_indexing_sync_tiled_patterns.md](knowledge/cuda_indexing_sync_tiled_patterns.md) v0.1。
- 最新教师资料与课堂页码映射：[TEACHER_NOTES_EXAM_MAP.md](TEACHER_NOTES_EXAM_MAP.md) v0.8 §16–18。

- OpenCL / OpenACC / OpenMP / MPI / Multi-GPU：[knowledge/parallel_programming_models_opencl_openacc_openmp_mpi.md](knowledge/parallel_programming_models_opencl_openacc_openmp_mpi.md) v0.1。


- 新增 Tile 编程笔记：[knowledge/triton_tilelang_cutile.md](knowledge/triton_tilelang_cutile.md)。
- 新增 CANN 笔记：[knowledge/cann_ascend_c.md](knowledge/cann_ascend_c.md)，标记为官方资料补充，教师讲义待取得。
- 新增大模型/FlashAttention 笔记：[knowledge/llm_gpu_programming_flashattention.md](knowledge/llm_gpu_programming_flashattention.md)，标记为论文补充，教师原版讲义待取得。
- 10题样板：[questions/SAMPLE_10Q_v0.1.md](questions/SAMPLE_10Q_v0.1.md)。
- 评分答案隔离：[answer_key_private/SAMPLE_10Q_ANSWER_KEY_v0.1.md](answer_key_private/SAMPLE_10Q_ANSWER_KEY_v0.1.md)。
- 三轮评测表：[evaluation/SAMPLE_10Q_SCORECARD_v0.1.md](evaluation/SAMPLE_10Q_SCORECARD_v0.1.md)。
- 语料排除规则：[MODEL_CORPUS_POLICY.md](MODEL_CORPUS_POLICY.md)。
- 本机部署步骤：[LOCAL_MODEL_QUICKSTART.md](LOCAL_MODEL_QUICKSTART.md)。

- Ctrl+F PDF 速查册：待知识笔记和题库稳定后生成；原始课程 PDF 保留为独立原文兜底。

- 本地考试助手 System Prompt：[LOCAL_EXAM_ASSISTANT_PROMPT_v0.1.md](LOCAL_EXAM_ASSISTANT_PROMPT_v0.1.md)，要求资料优先、页码引用、区分课堂内容与外部补充。


用户已选择 LM Studio Bionic。它是独立于传统 LM Studio 的 Windows 应用，支持本地模型；本项目考试时只使用 Local 模式，不使用 Cloud/Remote。详见 [Bionic 部署指南](LOCAL_MODEL_QUICKSTART.md)。
