# Windows 本地模型首轮部署清单

- Task ID：GPU-EXAM-KB-2026
- 日期：2026-12-05（Asia/Shanghai）
- 硬件参考（来自此前用户提供/确认的设备记录，部署前须现场复核）：AMD Ryzen 7 5800H；NVIDIA GeForce RTX 3060 Laptop GPU，6 GB GDDR6；系统可用内存约 14 GB。旧记录中的驱动版本可能已变化。
- 状态：准备完成，等待用户在本机执行；本文件不声称已安装或实测。

## 硬件复核

**2026-12-05 用户已提供实际 `nvidia-smi` 输出，首轮复核通过：**
- GPU：NVIDIA GeForce RTX 3060 Laptop（控制台名称被截断；结合此前设备记录确认），总显存 6144 MiB。
- Driver：546.30；驱动报告 CUDA Version 12.3。
- 当时显存占用：39 MiB / 6144 MiB，GPU Util 0%，P8，10W / 88W。
- 温度 55°C；Steam 和 QQ 显示为 C+G 图形进程，未见 AI 计算负载。
- WDDM 下进程表的单进程显存显示 N/A，因此以总显存占用作为本次空闲快照，不对进程显存作细分。

这确认显卡可见且当时基本空闲，但尚未验证 LM Studio 的 CUDA Runtime 能否加载模型。

在 Windows PowerShell 中运行：

```powershell
nvidia-smi
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
```

确认输出中的 GPU 名称、显存总量和驱动版本。预期设备记录为 RTX 3060 Laptop GPU / 6 GB，但以本机当前输出为准。如果提示找不到命令或没有设备，不要自行安装 CUDA Toolkit；先把完整输出发回，判断是驱动、PATH 还是设备识别问题。

可同时打开任务管理器 → 性能 → GPU，确认独显是否显示为 GPU 1 / NVIDIA RTX 3060。

## 0. 这次只做最小闭环

第一轮只需要：
1. LM Studio Windows 桌面应用；
2. Qwen3.5-4B Q4_K_M；
3. LM Runtime（LM Studio 内部运行时）；
4. 一个基础问答测试。

先不要安装 Python RAG 框架、向量数据库、CUDA Toolkit 或额外 GPU SDK。先确认模型在笔记本能稳定运行，再决定是否需要自建检索程序。

## 1. 安装 LM Studio

- 官方下载：https://lmstudio.ai/download
- 选择 Windows x64 安装包。
- 安装后启动 LM Studio。
- 记录 LM Studio 版本号。
- 在 Runtime 管理界面确认有可用的 llama.cpp Runtime；若没有，趁联网时下载。

## 2. 下载首测模型

在 Discover / Models 中搜索：

`Qwen3.5-4B`

选择：
- 发布来源：`lmstudio-community/Qwen3.5-4B-GGUF`
- 量化：`Q4_K_M`
- 文件大小：约 2.71 GB

模型页：https://lmstudio.ai/models/qwen/qwen3.5-4b  
GGUF 仓库：https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF

本轮只做文本问答，不需要额外下载视觉投影文件。模型权重 2.71 GB 不等于总运行内存；Runtime、KV Cache、Windows 和文档索引还会占用内存。

## 3. 首轮加载设置（RTX 3060 6GB 保守方案）

- Runtime：在 LM Studio Runtime 管理中查看 Windows NVIDIA CUDA 版 llama.cpp Runtime 的具体版本/要求。当前驱动 546.30 对应驱动报告 CUDA 12.3；NVIDIA 对 CUDA 12.3 Update 1 列出的对应 Windows 驱动为 546.12，而 CUDA 12.4 GA 对应 551.61。不要假设所有 CUDA 12 Runtime 都有相同要求；若 Runtime 提示驱动过旧，先停止并把提示发回，不要安装 Toolkit 或随意升级驱动。若确实需要更高驱动，再优先核对 Lenovo/NVIDIA 官方笔记本驱动包及当前系统兼容性。
- Context Length：第一次先设 4096（4K）完成加载和 Smoke Test；确认显存与系统内存有余量后，再提高到 8192（8K）测试文档问答。不要一开始使用模型卡最大上下文。
- GPU Offload：先 Auto；若界面提供 GPU Layers，可尝试尽可能多地 offload，但以成功加载、稳定生成且不发生 OOM 为准。6 GB 显存还要容纳 CUDA context、计算缓冲区和 KV Cache，不能只按 2.71 GB 权重文件估算。
- CPU Threads：先用 Auto；若需要手动测试，可从 8 个物理核心开始。
- 如果显存不足：先把 Context 降回 4K，再减少 GPU offload 层数，让部分层留在 CPU；不要立即换模型或改系统设置。
- 本阶段不需要单独安装 CUDA Toolkit；先使用 LM Studio 随 Runtime 提供的推理后端。
- 其他采样参数：首轮先保持模型默认设置并记录；正式三轮评测时再冻结同一组参数。
- 不需要 H20，也不需要修改任何 GPUwork CUDA 工程文件。

## 4. 基础问答 Smoke Test

新建一个干净聊天，依次问：

**测试 A：概念**

> 请用中文解释 CUDA 中 Thread、Warp、Block 三者的关系。若题目没有给出 Warp 大小，回答时要指出哪些内容依赖具体硬件架构。

**测试 B：简单计算**

> 一个 Warp 有 32 个 Lane，每个 Lane 读取一个 4-byte float，地址连续且按 32-byte 对齐。若按 32-byte transaction 统计，需要多少个 transaction？请写出计算过程。

**测试 C：不确定性**

> 如果没有给出 GPU 架构、Warp 大小和内存事务粒度，能否直接断言一次 Global Memory 访问固定需要 4 个 32-byte transaction？请说明条件。

运行时可另开 PowerShell 观察显存：

```powershell
nvidia-smi -l 1
```

记录模型加载前后显存占用；测试结束按 Ctrl+C 退出监控。

检查：
- 是否正常加载，不闪退；
- 中文输出是否完整；
- 数学/单位是否正确；
- 是否会主动说明适用条件，而不是编造硬件参数；
- RAM 峰值、模型加载时间、首 Token 延迟、生成速度。

## 5. 使用课程 System Prompt

基础模型 Smoke Test 通过后，将 [LOCAL_EXAM_ASSISTANT_PROMPT_v0.1.md](LOCAL_EXAM_ASSISTANT_PROMPT_v0.1.md) 的完整内容粘贴到本地聊天的 System Prompt / 系统提示词位置（若当前界面没有独立 System Prompt 栏，可作为第一条固定指令发送，并在三轮评测中保持一致）。

它要求模型优先依据教师资料、区分外部补充、标注文件/页码、条件不足时不猜测。先保存一份本地副本，之后 Bare / Manual-page / Auto-RAG 三轮评测都使用同一版本。

## 6. 首轮文档问答测试

模型基础问答和 System Prompt 设置通过后：
1. 先把 `knowledge/memory_coalescing.md` 或 `knowledge/cuda_indexing_sync_tiled_patterns.md` 作为文档附加到聊天。
2. 再尝试附加一份原始课程 PDF，例如 `周05.pdf`。
3. 询问一个明确页码/知识点问题，例如：“请根据周05.pdf 第32–35页解释 coalesced 与 uncoalesced load，并给出来源页码。”
4. 记录模型是否找到正确内容、是否引用真实页码、是否把外部知识混成课堂原文。

LM Studio 官方支持 PDF/DOCX/TXT 文档问答与 RAG，但内置检索是否能稳定返回精确 PDF 页码仍需实测。若页码不可靠，不要强迫模型猜页码；后续再做本地全文索引和页码映射。

## 7. 何时下载对照模型

只有当 Qwen3.5-4B 出现明显内存压力、速度过慢或回答质量不适合本任务时，再下载：

- `Qwen3-4B-Instruct-2507`
- `Q4_K_M`
- 约 2.5 GB
- 模型页：https://lmstudio.ai/models/qwen/qwen3-4b-2507

对照时保持相同 Context、Runtime 尽可能一致、相同测试题和相同评分标准。

## 8. 离线验收前置条件

暂时不要断网。先确保以下项目都已下载并可本地使用：
- LM Studio 安装包；
- 模型权重；
- Runtime；
- 若 RAG 需要独立 Embedding 模型，也必须下载到本机；
- 课程 PDF、知识笔记和检索索引。

LM Studio 官方离线说明：https://lmstudio.ai/docs/app/offline  
Chat with Documents 说明：https://lmstudio.ai/docs/app/basics/rag

模型聊天、文档 RAG 和 localhost API 在所需文件下载完成后可离线运行；模型搜索、下载和 Runtime 更新需要网络。

## 9. 本轮需要回报的最少信息

完成硬件复核、安装、模型下载、加载和 A/B/C Smoke Test 后，只需告诉我：
- LM Studio 是否成功启动；
- Qwen3.5-4B Q4_K_M 是否成功加载；
- 测试 A/B/C 是否有明显错误；
- LM Studio 显示的模型运行内存/系统 RAM 大致情况；
- 生成速度大致是“可接受 / 很慢 / 无法运行”。

然后我们再继续文档检索，不提前安装不必要的依赖。
