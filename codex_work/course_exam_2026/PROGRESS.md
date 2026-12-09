# GPU 期末离线 AI 与题库 — 进度看板

- Task ID：GPU-EXAM-KB-2026
- Owner：用户
- 最近更新：2026-12-09（Asia/Shanghai）
- 当前目标：完成课程复习知识库、独立题库和可断网使用的本地 AI。
- 进度口径：只记录有文件或测试证据的完成项；未在用户笔记本运行的内容不标记为实测。

## 当前总览

**状态：已有 10 份知识笔记、10 道 GENERATED 样板题与独立评分资料；公开历年原卷首轮检索未找到可核验完整原卷。2026-12-09 已建立本地教师 PDF 语料包 v0.1.0：9 份课程 PDF、1,308 页，含逐页文本、SQLite/JSONL 离线搜索和页码主索引。Bionic Library 已识别 Qwen3.5-4B Q4_K_M，CUDA llama.cpp 2.86.0 已选；首次 Local 推理、Bionic 文档导入、断网重启仍待用户本机验证。**

| 阶段 | 状态 | 当前证据 / 下一步 |
|---|---|---|
| Phase 0 课程范围与材料盘点 | 当前上传批次完成 | 10 份上传 PDF：9 份课程讲义（1,308 页）+1 份无关文件；清单已更新 |
| Phase 1 外部参考资料登记 | 持续补充 | SOURCE_REGISTER.md；教材、NVIDIA/Huawei 官方文档、Triton/TileLang/cuTile、FlashAttention 已登记 |
| Phase 1A 教师 Gitee / 课堂页码映射 | 首轮完成并归档 | TEACHER_NOTES_EXAM_MAP.md v0.8；仅用于定位考试相关知识，不继续审查教师代码实现 |
| Phase 2 知识笔记与原始资料库 | 进行中 | 10 份 GitHub 知识笔记已建立；本地教师 PDF 语料 v0.1.0 已建（9 PDFs / 1,308 页 / SQLite + JSONL）；知识笔记和精选 Gitee 规格仍待合并到本地包 |
| Phase 3 10 道测试题与独立答案 | 样板已建立 | 10 道 GENERATED 题、独立评分答案、三轮评测表；教师原题/标准答案尚未取得 |
| Phase 3A 公开考试资料检索 | 首轮完成 | 未找到可核验完整历年原卷；确认教师 4-Lane SIMT 手算提示；登记 GPU-Tutor 2025 学生项目题库，标记 STUDENT_PROJECT，待筛选 |
| Phase 4 Bionic 本地模型样板 | 进行中：模型已识别，引擎已选择 | 下一步先做 Qwen Local 首次推理，再只导入 `bionic_import/周05.txt` 测试页码保留；若失败则用本地 `search_kb.py` 作为检索入口。 |
| Phase 5 断网重启验收 | 未开始 | 模型、Runtime、Embedding、资料索引准备好后再断网重启 |

## 本机模型文件与 Bionic Library（2026-12-06）

- Windows 截图显示 `E:\0_Venus\local_models\Qwen3.5-4B-Q4_K_M.gguf` 已存在，大小显示为 2,644,057 KB。Bionic 的 Models directory 指向同一根目录，Library 显示 0 models。
- 随后用户截图显示 Library 已识别 1 个模型，条目为 Qwen3.5 4B / GGUF / Q4_K_M / 2.71 GB；Runtime 显示 5 engines、3 frameworks，GGUF 选中 CUDA llama.cpp (Windows) 2.86.0。实际加载和推理待测。详见 [交接](../coordination/outbox/20261206-bionic-local-gguf-discovery.md)。

## 上轮完成（2026-12-05）

- 明确并纠正项目方向：本项目以期末考试复习、题库和本地离线 AI 为唯一主目标；不继续追查或修复教师 GPU RTL/模拟器代码。
- SIMT 知识笔记升级为 v0.3，保留教师公开规格与课堂 PPT 支持的 4-lane 手算内容，移除代码实现审查内容。
- 新建 Triton/TileLang/cuTile 知识笔记 v0.1：周08.pdf pp.12–21、23–33、44–51、104–116。
- 新建 CANN/Ascend C 知识笔记 v0.1：按课程大纲第11–12周范围，以华为官方文档补充；明确标记教师讲义尚缺。
- 新建 LLM GPU Programming / FlashAttention 知识笔记 v0.1：结合周08.pdf pp.44–51 与 NeurIPS 2022 论文；明确标记第13–14周教师原版讲义尚缺。
- 建立 questions/SAMPLE_10Q_v0.1.md：10道跨知识域 GENERATED 练习题，覆盖 GPU 架构、SIMT、Scheduler、Coalescing、Shared Bank、CUDA Tiling、并行模型、Triton、Tile/CANN、FlashAttention。
- 建立 answer_key_private/SAMPLE_10Q_ANSWER_KEY_v0.1.md、evaluation/SAMPLE_10Q_SCORECARD_v0.1.md 和 MODEL_CORPUS_POLICY.md；评分答案和评测结果明确排除模型语料。
- 在线核对模型目录：Qwen3.5-4B Q4_K_M 约2.7–2.8GB；Qwen3.5-9B Q4_K_M 约5.8–6.2GB；Qwen3-4B-Instruct-2507 Q4_K_M 约2.5GB。Qwen 官方通用基准显示 9B 高于 4B，但不代表课程题成绩。决定采用 4B 部署基线 + 9B 质量挑战者的分阶段 A/B，不先下载多个模型。所有候选尚未在笔记本下载或运行。
- 查阅 LM Studio Bionic 官方本地模型、Local/Cloud 选择和离线能力说明；模型聊天、文档问答和本地服务在所需文件下载后可离线，但运行时/模型/Embedding 必须提前准备。

## 题库结构

| 题号 | 知识域 | 题型 |
|---|---|---|
| Q01 | GPU 总体架构 / NoC / L2 / DRAM | 结构解释 |
| Q02 | 4-lane SIMT 分支分歧 | 手算追踪 |
| Q03 | Warp Scheduler / Scoreboard / Operand Collector | 机制分析 |
| Q04 | Global Memory Coalescing | 定量计算 |
| Q05 | Shared Memory Bank Conflict | 定量计算 |
| Q06 | CUDA Indexing / Tiled MatMul / Synchronization | 计算 + 代码推理 |
| Q07 | OpenCL / OpenACC / OpenMP / MPI | 对比与场景选择 |
| Q08 | Triton Fused Softmax | 算法与边界处理 |
| Q09 | TileLang / cuTile / Ascend C Tiling | 编程抽象比较 |
| Q10 | LLM GPU Programming / FlashAttention | 算法与 IO 分析 |

全部为 GENERATED，不是教师原题或考试预测。取得教师习题后再补入 TEACHER 标签题目。

## 速查 PDF 备份

- 状态：待生成。
- 计划：知识笔记与题库内容稳定后，整理自写摘要、公式、页码索引和题目为可 Ctrl+F 的 PDF。
- 原始课程 PDF 仍保留在 Project Sources / 用户本地，作为原文兜底；未确认分享权限前不复制教师 PDF 二进制到 GitHub。

## 材料缺口

1. CUDA 编程第5课讲义。
2. 第11–12周 CANN 教师讲义。
3. 第13–14周 NVIDIA 大模型 GPU 编程教师原版讲义。
4. 第15周总复习资料。
5. 教师习题、作业题、标准答案和历年试卷（若有）。

缺失资料不阻塞本地模型首测；收到后按大纲增量更新笔记和索引。

## 当前下一步（建议执行顺序）

1. 进入 Bionic 新会话，使用 Local → Qwen3.5 4B，若可配置则使用 4K Context。先试 Q04 无资料版，记录模型加载、RAM、首 Token 延迟、生成速度和 Runtime 版本；如加载失败，记录完整报错。
2. 用一份知识笔记和一份课程 PDF 测试内置 Chat with Documents，核对文件名、页码和检索质量；页码不可靠时再开发本地全文索引。
3. 使用 10 道 GENERATED 样板题完成 Bare / Manual-page / Auto-RAG 三轮评测。
4. 如首测资源或效果不理想，再下载 Qwen3-4B-Instruct-2507 Q4_K_M 做对照。
5. 继续收集缺失教师讲义与教师习题；不阻塞首轮部署。

## 语料与评测隔离

- 允许入库：课程 PDF 文本/页码索引、知识笔记、官方文档摘要、精选公开教师资料。
- 评测题集 questions/ 默认不入 RAG 索引；题干作为 Prompt 直接发送。
- 永久排除：answer_key_private/、evaluation/、教师答案、教师内部/助教专用资料。
- 必须使用 allowlist，不允许扫描整个目录后无差别入库。
- Bare / Manual-page / Auto-RAG 三种模式使用相同题干、模型和采样参数；评分答案只由人工查看。

## 教师资料与考试线索

- 课程大纲 02周-2026秋.pdf pp.5–6 明确课程周次和知识范围；pp.18–19 明确期末第16周、线下纸质、开卷。
- NutShellGPUbackend / GuidanceHW2Basic.md §4.1 明确将 4-lane SIMT 宽度与期末手算题联系起来；Q02 因此列为高优先级 GENERATED 练习，但不是教师原题。
- NutShellGPU 03 册 §4.7 的 A/B/F/C/D/E/G mask 路径作为手算练习来源；课堂 03周.pdf、9-10周.pdf 的其他 SIMT 示例单独保留，不混为同一题。
- HW1/HW2 指导和教师规格用于补充课程概念与题型，不把作业参数自动当成考试参数。
- 教师工程代码审查历史材料不属于当前考试复习任务，不再推进。

## 更新规则

- 用户每次发起本项目的新任务、上传新材料或要求检查进度时，更新本看板、任务书和 CHATGPT_LATEST.md。
- 新资料记录来源、版本/commit、访问日期、文件路径、页码/章节和 SHA256（能取得时）。
- 原始资料、教师答案、学生知识笔记和模型索引分开管理；任何新增资料不得覆盖原始文件。
- 不进行未经要求的后台轮询。


## 硬件部署方案更新（2026-12-05）

- 根据此前设备记录，将笔记本配置补充为 Ryzen 7 5800H + NVIDIA RTX 3060 Laptop GPU（6 GB GDDR6）+ 约14 GB 系统内存。
- 此记录尚未通过本轮本机命令复核；当前驱动版本和可用显存仍待 nvidia-smi 输出。
- Bionic 首测调整为 4K Context 起步、Auto GPU Offload（若界面提供可配置项）；基础问答稳定后再测试 8K。若 OOM，优先降低 Context 或 GPU Layers。
- 不需要单独安装 CUDA Toolkit；先使用 LM Studio 自带/管理的兼容 Runtime。未在笔记本实测前不宣称模型已能全层驻留显存。

- 新建 LOCAL_EXAM_ASSISTANT_PROMPT_v0.1.md：定义查资料/解题两种模式、教师资料优先级、页码引用和不确定性规则；待模型加载后进行实际效果测试。


## 本机 GPU 复核（2026-12-05）

- 用户在 Windows PowerShell 提供 nvidia-smi 输出：NVIDIA GeForce RTX 3060 Laptop，6144 MiB；Driver 546.30；nvidia-smi 报告 CUDA Version 12.3。
- 快照：39 MiB / 6144 MiB，GPU Util 0%，P8，10W / 88W，55°C。Steam、QQ 为 C+G 图形进程；WDDM 进程表的显存列为 N/A。
- 结论：GPU 被驱动正常识别，采样时基本空闲。该输出不代表 CUDA Toolkit 已安装，也不证明 LM Studio Runtime 已成功加载。
- 驱动兼容性提醒：NVIDIA CUDA Release Notes 将 546.12 列为 CUDA 12.3 Update 1 对应 Windows 驱动，将 551.61 列为 CUDA 12.4 GA 对应 Windows 驱动。应根据 LM Studio Runtime 实际要求选择，不提前假设 546.30 能运行任意 CUDA 12 Runtime；若提示驱动不足，先回报提示再决定是否更新驱动。
- 尚未下载 LM Studio、Runtime 或模型，未进行推理测试。


## Bionic 选型更新（2026-12-05）

- 用户说明已下载 LM Studio Bionic 安装包。官方文档确认 Bionic 是与传统 LM Studio 分开的 Windows 应用，支持本地模型；本轮不要求另装传统 LM Studio。
- 模型下载入口：Settings → Local Models → Explore；下载后在 Library 查看，并在 Session 模型选择器中明确选择 Local。
- Runtime 入口：Settings → Runtime；检查兼容的 Windows NVIDIA llama.cpp Runtime。当前驱动 546.30；若 Runtime 提示驱动不兼容，先保存报错，不自行升级驱动。
- Bionic 同时支持 Cloud / Remote 模式。考试系统必须使用 Local；Cloud 依赖网络和账户计费，Remote 依赖其他设备。
- 首轮文档工作流可测试 Bionic Work Project，但页码引用准确性未验证；若不可靠，再评估传统 LM Studio Chat with Documents 或独立本地页码 RAG。
- 目前只确认安装包已下载；Bionic 是否安装启动、模型是否下载和推理均未确认。


## Bionic 界面实测回报（2026-12-05）

用户提供两张实际界面截图：
- Settings → Runtime：Installed packs 显示 0 engines / 0 frameworks；Runtime selections 显示 No compatible runtimes；Additional engines 列出 Vulkan llama.cpp (Windows) v2.86.0（21.76 MB）、CUDA llama.cpp (Windows) v2.86.0（632.06 MB）、CPU llama.cpp (Windows) v2.86.0（8.45 MB）。当前 RTX 3060 Laptop 应优先尝试 CUDA llama.cpp，但尚未下载/安装。
- Local Models → Explore：打开内置 Qwen3.8 27B staff pick 时显示 Network connection failed、Loading download options；底部提示 Hugging Face search failed, showing matching staff picks only。说明 Bionic 当前模型目录/下载选项请求存在网络连接失败；不能据此认定 Windows 全局断网，也不能认定模型文件无法通过其他网络路径下载。
- 下一步先诊断 Bionic 到 Hugging Face / LM Studio 服务的访问与代理路径；不要升级 NVIDIA 驱动、安装 CUDA Toolkit、关闭 TLS 证书验证或重复尝试多个模型。
- 官方离线说明明确：模型搜索、模型下载和 Runtime 下载均需网络；已下载模型的本地推理及本地文档处理可离线。参考：https://lmstudio.ai/docs/app/offline
- 官方 Bionic 下载流程：Settings → Local Models → Explore 搜索/下载，下载后在 Library 确认，并在 Session 中选择 Local。参考：https://lmstudio.ai/docs/bionic/models/download-local-models
- 当前证据只来自用户截图；尚未运行本机网络诊断、下载 Runtime 或模型。


## 浏览器直下模型方案（2026-12-05）

- 用户确认 Chrome/Edge 可以打开 Hugging Face 和 LM Studio 网站，但 Bionic Explore 报 Network connection failed。
- 已找到 Qwen3.5-4B Q4_K_M 的 Hugging Face 官方直链，大小约 2.71 GB；SHA256：`25082a7dd3776cc3c741c6347d3bd04523f05796607b3fbc32fa3a25dfa1418c`。
- 可先用浏览器下载 GGUF，PowerShell 用 Get-FileHash 校验。
- Bionic 对外部 GGUF 的手动导入入口尚未从官方 Bionic 文档确认；下载后先查看 Settings → Local Models → Library，不要擅自移动文件。
- 模型文件下载与 Runtime 安装是两个独立步骤；仍需安装 CUDA llama.cpp (Windows) v2.86.0（或兼容版本）才能用 Bionic 推理。
- 当前状态：已提供直链；用户尚未确认开始/完成下载；模型未导入、Runtime 未安装、推理未测试。


## 模型规格重新评估（2026-12-05）

- 决策：不直接把 4B 定为最终模型，也不因追求更大参数量直接跳到 27B/35B。采用 Qwen3.5-4B Q4_K_M 作为部署基线，Qwen3.5-9B Q4_K_M 作为质量挑战者。
- Qwen 官方模型卡的通用基准中，9B 高于 4B：MMLU-Pro 82.5 vs 79.1；C-Eval 88.2 vs 85.1；GPQA Diamond 81.7 vs 76.2；HMMT Feb 25 83.2 vs 74.0。此数据是模型方报告的通用基准，不可当成本课程期末准确率。
- 9B Q4_K_M GGUF 约 5.8–6.2GB，接近/超过 RTX 3060 Laptop 6GB VRAM；需 CPU/GPU 混合加载，14GB RAM 可能有压力。是否能稳定运行取决于实际 offload、Context、KV cache、运行时与系统占用。
- Qwen4-35B-A3B 虽每 token 激活约 3.8B 参数，但模型规模约 35B 主参数 + 20.5B PLE 参数，远超本机内存预算；不作为本地候选。
- 评测要求：同一批 10 题、同一资料、相同 System Prompt / Context / 评分标准，比较正确性、推导、来源页码、幻觉、延迟、生成速度、峰值 RAM/VRAM。若 9B 的实际收益不够抵消资源代价，保留 4B 并优先优化 RAG。


## 多厂商模型选型修订（2026-12-05）

用户指出模型不应默认限定为 Qwen。已将候选扩展为三家模型家族：
- Qwen3.5-4B Q4_K_M：低内存基线候选，约 2.7–2.8GB。
- Gemma 4 E4B-it Q4_K_M：Google 非 Qwen 挑战者，约 5.2–5.4GB；GGUF 显示 8B 总参数，不是 4B 总参数；内存估算约 7.9GB，需混合加载并观察约14GB系统内存。
- Phi-4-mini-instruct Q4_K_M：Microsoft 轻量数学/逻辑候选，3.8B，约2.5GB；模型卡列出包括中文在内的24种语言，但训练知识截止2024-06，须验证中文专业表达。
- Qwen3.5-9B 暂缓，不作为首轮必须候选；先跨厂商比较小模型。
- OpenWeights Bench 的通用测试给出 Gemma4 E4B-it Overall 95.5 / Coding 89.9，Qwen3.5-4B Overall 90.9 / Coding 82.1；名次区间较宽且不是课程考试，不能据此直接决定赢家。
- 首轮建议 Qwen3.5-4B 与 Phi-4-mini；若 RAM/VRAM 余量允许，再加入 Gemma4 E4B-it。统一10道题、资料、提示词、4K Context和评分标准。
- 尚未在用户笔记本下载或实测任何模型。Bionic 网络/Runtime 安装仍是部署前置条件。

## Bionic 香港出口网络与模型下载下一步（2026-12-05）

- 用户说明当前网络出口使用香港 IP；Chrome 可打开 Hugging Face 与 LM Studio。
- 暂无证据表明 Bionic 在香港 IP 下存在地区性封锁；不将问题归因于“香港 IP 不支持”。
- Hugging Face 官方说明，模型文件下载会重定向到独立 Xet/CDN 主机；主页可打开不等于模型大文件下载链路可达。
- 已给用户固定 revision 下载链接：Qwen3.5-4B-Q4_K_M.gguf，revision e52a809eba94f740f51bdd80a73f189d06ac9347，2.71GB，SHA256 25082a7dd3776cc3c741c6347d3bd04523f05796607b3fbc32fa3a25dfa1418c。
- 用户尚未确认下载完成。若 Chrome 下载成功，证明当前浏览器到模型文件 CDN 的链路可用；若失败，再检查下载报错和重定向后的 Xet/CDN 域名。
- Bionic 官方流程要求下载后在 Settings → Local Models → Library 检查索引，再在 Session 选择模型；官方文档尚未确认手动导入外部 GGUF 的具体入口。
- Runtime 与模型文件分离：仍需单独安装 CUDA llama.cpp Windows Runtime（截图显示 v2.86.0，632.06MB）；尚未安装或验证兼容性。

## 公开期末资料检索结果（2026-12-05）

- 首轮公开检索未找到可核验的完整国科大《GPU架构与编程》历年期末原卷或教师标准答案；不代表校内/私人资料不存在。
- 已确认教师明确提示：NutShellGPUbackend / GuidanceHW2Basic.md §4.1 提到期末 4-Lane SIMT 手算题。对应 NutShellGPU 03 册 §4.7 的 4-lane 嵌套分支/SIMT Stack 例子是学习来源，不是已确认原题。
- 找到 2025 秋季国科大同课程学生项目 GPU-Tutor。`processed_dataset_converted.json` 有 8,140 条记录；基础/拓展评测文件 105/191 条；另两组独立评测文件 100/95 条；695 条 Doubao 生成数据在分章文件与汇总文件中重复出现，去重后只计 695 条。
- GPU-Tutor 的 test_dataset 与 test_ground_truth 同名文件题干不重合，评测脚本会用选定文件内的 output 作为参考答案并计算 ROUGE-L；这些是学生自建评测数据，不是教师原题。docs 目录主要是 2025 大作业二材料，不是期末卷。
- 详细报告：[PUBLIC_EXAM_RESOURCE_REVIEW.md](PUBLIC_EXAM_RESOURCE_REVIEW.md)。来源登记：[SOURCE_REGISTER.md](SOURCE_REGISTER.md)。
- 下一步：优先把 4-Lane SIMT 手算做成多种 GENERATED 练习；再人工筛选 GPU-Tutor 学生题库，来源标记 STUDENT_PROJECT，答案隔离保存。
\n## 本地教师 PDF 语料包 v0.1.0（2026-12-09）\n\n- 纳入 9 份 GPU 课程讲义，共 1,308 页；排除 1 份具身智能背景文件。\n- 原始 PDF 副本与当前 Project 上传件 SHA256 逐一核对，9/9 一致。\n- 每份 PDF 提取为带物理页码标记的 TXT；同时建立 `pages.jsonl` 与 SQLite FTS5 trigram 索引。\n- 离线搜索测试：`访存合并`、`SIMT Stack`、`OpenCL`、`Active Mask`、`Triton` 均命中；JSONL fallback 也通过。\n- ZIP 完整性 PASS，30 个文件；压缩包 SHA256：`9027d7f75a4d702f660abb3812ee9ac03cfa47556976bdd7383dd990c09916fa`。\n- `11周2.pdf` 实际 347 页（旧清单 346 页已修正）。新增 `13、14周.pdf` 99 页，内容为 GPU 架构简介（四）/一级存储结构，不能替代仍缺的 NVIDIA 大模型 GPU 编程原版讲义。\n- 限制：文本提取不能替代原 PDF 的图、表、公式截图；Bionic 文档导入和页码保留尚未本机实测。\n- 本地包不含 answer_key_private、evaluation 或 GENERATED 测试题；现有 10 份 GitHub 知识笔记和教师 Gitee 规格仍未合并到 ZIP。\n- 交接：[构建报告](../coordination/outbox/20261209-gpu-exam-local-corpus-build.md)。\n