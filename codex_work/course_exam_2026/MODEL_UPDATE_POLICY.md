# 本地模型与知识库更新策略

## 1. 不把“更新知识”误认为“重新训练模型”

当前方案是：

**预训练本地 LLM + 本地检索增强生成（RAG）+ 经人工审阅的知识笔记。**

这不是从零训练模型，也不是每次加资料都微调模型。模型权重负责语言理解、推理和组织答案；课程资料与知识笔记通过检索提供事实依据。

## 2. 新增资料时如何更新

新增一份 PDF、PPT、Markdown、网页导出或源码时：

1. 保存原始文件，记录来源、版本、日期和 SHA256。
2. 解析文本；扫描图、架构图和复杂公式需要人工补充说明。
3. 按章节/页码或代码文件/行号切分。
4. 更新知识地图、来源登记和必要的人工知识笔记。
5. 重新计算新增内容的 Embedding，并更新本地向量索引。
6. 运行固定回归题，检查检索是否找到正确来源、回答是否准确、页码/行号是否正确。
7. 若资料被修订或删除，更新索引并保留版本记录。

如果只是新增少量资料，可以只增量更新；如果更换 Embedding 模型或分块策略，通常应重建整个向量索引。

## 3. 哪些东西可以修改

| 组件 | 是否可修改 | 典型更新 |
|---|---|---|
| 原始资料库 | 可以 | 加入新讲义、Gitee 文档、源码、论文 |
| 人工知识笔记 | 可以 | 补充、纠错、扩展并保留来源 |
| RAG 向量索引 | 可以 | 新增/删除/重建文档 Embedding |
| 检索参数 | 可以 | chunk size、overlap、top-k、过滤规则 |
| 系统提示词 | 可以 | 要求先引用来源、区分课堂口径和扩展知识 |
| Embedding 模型 | 可以 | 替换模型，但要重新生成向量 |
| 基础 LLM 权重 | 可以换版本 | 更换 Qwen 模型或量化版本 |
| LLM 微调/LoRA | 技术上可以 | 需要额外数据、训练资源和评估；当前不建议 |

## 4. 当前推荐

- 保持基础模型权重不变，先把 RAG 做好。
- 不因新增资料而重新训练 Qwen。
- 以课程大纲组织语料，而不是将整个 Gitee 仓库无筛选灌入。
- 课程原始资料、扩展参考、人工笔记、题目和答案分开管理。
- 教师标准答案始终放在独立的 answer_key_private/，不得进入模型检索语料。
- 新增资料后必须运行回归题，防止旧知识被新资料挤出检索结果，或不同版本内容相互冲突。

## 5. 离线要求

- 模型权重、Embedding 模型、Bionic 所需 llama.cpp Runtime、文档解析依赖和完整向量索引应在考试前准备好。
- 新资料加入后，须在本地完成解析和索引更新。
- 断网重启后再次验证检索与回答。
- 考试时只选择 Bionic 的 Local 模型；不使用 Cloud（需要互联网及账户计费配置）或 Remote（依赖另一台设备）。不访问 Gitee、Hugging Face、在线 API 或云端向量数据库。

Bionic 官方说明：本地模型下载后可在设备上推理；Cloud 模型需要互联网、账户登录和可用 credits。参考：https://lmstudio.ai/docs/bionic/models

## 6. 本地模型首测配置（2026-12-05）

在线资料确认以下候选已在 LM Studio / LM Studio Community GGUF 目录中出现，但尚未在用户笔记本实测：

| 角色 | 模型 | 量化 | 权重文件大小 | 备注 |
|---|---|---|---:|---|
| 基线 | Qwen3.5-4B | Q4_K_M | 约 2.7–2.8 GB | 更适合 6GB VRAM 的首次部署；先验证 Runtime、加载与本地文档流程 |
| 质量挑战者 | Qwen3.5-9B | Q4_K_M | 约 5.8–6.2 GB | 官方通用基准高于 4B；权重接近/超过 6GB VRAM，预计需要 CPU/GPU 混合加载，14GB RAM 有压力，必须实测 |
| 备用轻量对照 | Qwen3-4B-Instruct-2507 | Q4_K_M | 约 2.5 GB | 仅当 Qwen3.5-4B 兼容性/回答表现不佳时再考虑 |

- LM Studio 模型目录：https://lmstudio.ai/models/qwen/qwen3.5-4b
- Qwen3.5 GGUF：https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF
- Qwen3-4B Instruct 2507：https://lmstudio.ai/models/qwen/qwen3-4b-2507
- Qwen3.5-9B 官方模型卡：https://huggingface.co/Qwen/Qwen3.5-9B
- Qwen3.5-9B GGUF（Q4_K_M 文件约 5.8–6.2 GB，因发行包而异）：https://huggingface.co/SoAIHQ/Qwen3.5-9B-GGUF
- 此前设备记录为 RTX 3060 Laptop GPU / 6 GB GDDR6、Ryzen 7 5800H、约 14 GB 系统内存；部署时先用 nvidia-smi 复核当前 GPU、显存和驱动。
- 用户已下载 LM Studio Bionic 安装包。Bionic 是与传统 LM Studio 分开的应用，支持本地模型；本轮优先使用 Bionic，不必同时安装传统 LM Studio。
- Bionic 模型入口：Settings → Local Models → Explore；下载后在 Library 检查，并在 Session 模型选择器中选择 Local。
- Bionic Runtime 入口：Settings → Runtime；根据 Bionic 实际提供的 Windows NVIDIA llama.cpp Runtime 检查驱动兼容性。用户当前 Driver 546.30，nvidia-smi 报告 CUDA 12.3；若提示驱动不兼容，先保存报错，不自行升级驱动。
- 首次加载先用 4K Context，基础问答稳定后再试 8K；不直接使用模型卡最大上下文。
- 若 Bionic 提供 GPU Offload 设置，先 Auto，再按显存余量调整。若 OOM，先降低 Context 或减少 GPU Offload，不要把权重文件大小误当成总显存需求。
- 若 Bionic 对低层加载参数或页码检索控制不足，再考虑并行安装传统 LM Studio；两款应用可以并存，但不是当前首要步骤。
- 6 GB 显存需同时容纳模型权重、CUDA context、计算缓冲区和 KV Cache；约 14 GB 系统 RAM 还需容纳 Windows、Runtime、CPU offload 与文档索引。是否能全层 GPU offload 以实测为准。
- Q4_K_M 文件大小不等于运行时总内存占用；必须实测加载峰值、稳定对话时内存和长上下文内存。
- Qwen 官方模型卡公布的通用基准中，9B 高于 4B（如 MMLU-Pro 82.5 vs 79.1、C-Eval 88.2 vs 85.1、GPQA Diamond 81.7 vs 76.2、HMMT Feb 25 83.2 vs 74.0）；这些不是本课程期末题成绩，必须用相同的 10 道样板题做本地 A/B 评测。
- Qwen3.5-9B Q4_K_M 不适合承诺全层驻留 6GB VRAM；若测试，先保持 4K context、使用部分 GPU offload，监控系统 RAM/VRAM 和生成速度。若系统开始大量换页、OOM 或明显卡顿，停止该配置，保留 4B。
- 新发布 Qwen4-35B-A3B 的 3.8B 是每 token 激活参数，不是总权重规模；其约 35B 主参数 + 20.5B PLE 参数，不适合本机 6GB VRAM / 约14GB RAM。

### 首测步骤

1. 启动用户已下载的 LM Studio Bionic。
2. 在 Settings → Runtime 安装 CUDA llama.cpp Runtime；先下载 Qwen3.5-4B Q4_K_M，作为部署基线。确认稳定后，再视内存余量下载 Qwen3.5-9B Q4_K_M 作为质量挑战者；不要一开始同时下载多个模型。
3. 在新 Session 选择 Local 模型，以 4K Context 做首次基础中文问答与数学/代码解释测试；稳定且有显存余量后再测试 8K，记录模型名、Runtime、加载时间、RAM/VRAM、首 Token 和生成速度。
4. 使用一份知识笔记和一份课程 PDF 测试 Bionic Work Project 的本地文档工作流。
5. 验证文档问答是否返回可靠文件名和 PDF 页码；若页码不可靠，再评估传统 LM Studio Chat with Documents 或自有本地页码索引。
6. 对 4B 与 9B 使用相同的 10 道题、相同资料上下文、System Prompt、Context Length 和评分表，比较正确性、推导完整性、来源/页码准确率、幻觉、加载时间、首 Token 延迟、生成速度、峰值 RAM/VRAM。若 9B 的正确性提升不足以抵消显著速度/内存代价，保留 4B + 更好的 RAG。
7. Qwen3-4B-Instruct-2507 只作为后续轻量备用，不是当前优先对照。

### 离线前必须下载

- Bionic 安装包及所需 llama.cpp Runtime。
- 最终选定的 LLM 权重。
- 本地 Embedding 模型（如果实际 RAG 流程使用）。
- OCR / PDF 解析所需依赖（仅当资料存在扫描页并且确定要离线 OCR 时）。
- 全部课程 PDF、知识笔记和索引。
- 最终模型配置与提示词。

离线验收必须断网并重启；不能只测试“聊天窗口能打开”。


## 7. 多厂商模型候选：不限定 Qwen（2026-12-05）

本节 supersedes the earlier assumption that Qwen3.5-4B / Qwen3.5-9B are the only primary comparison. Qwen remains one candidate, not the predetermined winner.

### Shortlist for RTX 3060 Laptop 6GB VRAM / about 14GB system RAM

| Family / model | Proposed quantization | Approx. GGUF size | Why test it | Main constraint |
|---|---|---:|---|---|
| Alibaba Qwen3.5-4B | Q4_K_M | 2.7–2.8 GB | Strong Chinese/multilingual general use and coding; relatively modest memory footprint; convenient baseline | Must prove course-specific reasoning and citation quality |
| Google Gemma 4 E4B-it | Q4_K_M | 5.2–5.4 GB (converter-dependent) | Strong independent small-model coding/overall benchmark; multilingual and multimodal; useful non-Qwen challenger | E4B is not 4B total weights: GGUF reports 8B parameters; memory estimate around 7.9GB, so expect CPU/GPU hybrid loading and monitor 14GB RAM |
| Microsoft Phi-4-mini-instruct | Q4_K_M | approx. 2.5 GB (quantizer-dependent) | 3.8B model explicitly designed for memory/compute-constrained use and strong math/logic reasoning; MIT license; Chinese is among supported languages | Older model/training knowledge cutoff (June 2024); verify Chinese technical explanations and CUDA code performance on our own test set |

Sources:
- Qwen3.5-4B GGUF: https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF
- Gemma 4 E4B-it official model card: https://github.com/google-gemma/docs/blob/main/docs/models/gemma-4/model-card.md
- Gemma 4 E4B-it GGUF: https://huggingface.co/ggml-org/gemma-4-E4B-it-GGUF
- Microsoft Phi-4-mini-instruct model card: https://huggingface.co/microsoft/Phi-4-mini-instruct
- Independent OpenWeights Bench model results: https://openweightsbench.com/best/category/coding and https://openweightsbench.com/models/qwen-qwen3-5-4b

### What the available benchmarks do and do not say

- OpenWeights Bench (270-item battery across 13 categories) reports Gemma 4 E4B-it overall 95.5 and coding 89.9, while Qwen3.5-4B reports overall 90.9 and coding 82.1. The benchmark's rank intervals overlap broadly; this is a shortlist signal, not proof that Gemma will win our exam tasks.
- The benchmark's published memory estimates are approximately 7.9GB for Gemma 4 E4B-it and 3.2GB for Qwen3.5-4B. These are not measurements on the user's RTX 3060 laptop; do not treat its speed numbers as directly transferable.
- Microsoft describes Phi-4-mini-instruct as a 3.8B model for memory-constrained deployments and reasoning, especially math and logic; its model card lists 24 languages including Chinese and notes the publicly available training-data cutoff of June 2024.
- Vendor benchmarks and independent generic benchmarks cannot substitute for the project's own fixed 10-question test.

### Evaluation decision

1. Do not download the 9B Qwen challenger yet. First compare across model families at sizes that are plausible for this laptop.
2. After the Bionic Runtime is installed and its model-loading path is known, test Qwen3.5-4B and Phi-4-mini-instruct first; add Gemma 4 E4B-it if memory headroom permits.
3. Use the same 10 question stems, same course corpus, same system prompt, same retrieval chunks, 4K context initially, and comparable generation limits. Keep the answer key private.
4. Score: final answer correctness, derivation, units/assumptions, course-source/page accuracy, hallucinations, load time, first-token latency, tokens/s, peak RAM/VRAM, OOM or paging.
5. Prefer the model with the best exam score under reliable offline runtime and acceptable speed, not the biggest model or the highest generic leaderboard score.
6. Check each GGUF's chat template and Bionic/llama.cpp architecture compatibility before download. A model card or GGUF file existing does not prove compatibility with the installed Bionic runtime.
7. No model has yet been downloaded or run on the laptop. All performance claims remain hypotheses until measured.

## 8. User-selected first deployment model (2026-12-05)

The user explicitly chose Qwen3.5-4B Q4_K_M as the first local deployment model. This is a practical first prototype choice, not a decision that Qwen is the final winning model family. Cross-vendor evaluation remains open after the runtime and exam workflow are working.

- Repository: https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF
- Revision: e52a809eba94f740f51bdd80a73f189d06ac9347
- File: Qwen3.5-4B-Q4_K_M.gguf
- Size: 2,707,513,696 bytes (2.71 GB)
- SHA256: 25082a7dd3776cc3c741c6347d3bd04523f05796607b3fbc32fa3a25dfa1418c
- Pinned download: https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF/resolve/e52a809eba94f740f51bdd80a73f189d06ac9347/Qwen3.5-4B-Q4_K_M.gguf

Network interpretation:
- Browser access to huggingface.co and lmstudio.ai is confirmed by the user; Bionic Explore still fails.
- No evidence currently shows a Hong Kong IP regional block by LM Studio Bionic.
- Hugging Face model file downloads redirect to separate Xet/CDN hostnames, so opening the Hub homepage alone does not prove the large file endpoint is reachable.
- Download the pinned GGUF in Chrome first. Success distinguishes a Bionic app/catalog path problem from a broader HF file CDN route problem. Failure requires inspection of the final redirected host and browser error.
- Downloading a GGUF does not install the Bionic CUDA Runtime or guarantee Bionic indexes the external file. After download, verify SHA256 and inspect Settings → Local Models → Library.
