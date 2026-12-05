# Windows 本地模型首轮部署清单（LM Studio Bionic）

- Task ID：GPU-EXAM-KB-2026
- 日期：2026-12-05（Asia/Shanghai）
- 当前软件：用户已安装并打开 LM Studio Bionic，已提供 Runtime 与 Explore 界面截图。
- 硬件：AMD Ryzen 7 5800H；NVIDIA GeForce RTX 3060 Laptop GPU，6 GB GDDR6；系统可用内存约 14 GB。
- 状态：准备完成，等待用户在本机操作；本文件不声称模型已下载或实测。

## 1. 已确认的本机 GPU

2026-12-05 用户提供 Windows PowerShell `nvidia-smi` 输出：
- GPU：NVIDIA GeForce RTX 3060 Laptop，6144 MiB。
- Driver：546.30；nvidia-smi 报告 CUDA Version 12.3。
- 快照：39 MiB / 6144 MiB，GPU Util 0%，P8，10W / 88W，55°C。
- Steam 与 QQ 显示为 C+G 图形进程；WDDM 进程表的单进程显存显示 N/A。

结论：显卡驱动可识别设备，采样时基本空闲；尚未证明 Bionic Runtime 能成功加载模型。

## 2. 先用 Bionic，不必另装传统 LM Studio

LM Studio Bionic 是 LM Studio 的独立新应用，支持 Windows 和本地模型；它使用 LM Studio Runtime 执行本地推理。传统 LM Studio 是另一款应用，偏向直接聊天、Local API 和更细粒度的模型/运行参数设置。两者可以并存，但本轮先不必安装两套。

官方说明：
- Bionic 总览：https://lmstudio.ai/docs/bionic
- 本地模型下载：https://lmstudio.ai/docs/bionic/models/download-local-models
- 本地 / 云端 / 远程模型选择：https://lmstudio.ai/docs/bionic/models

**考试离线目标：只选择 Local（本地模型），不要选择 Cloud（云端模型）或 Remote（其他设备）。** 云模型需要互联网和账户计费配置；本地模型权重下载到笔记本后在本机推理。

## 3. 下载 Qwen3.5-4B Q4_K_M

在 Bionic 中：
1. 打开 Settings。
2. 进入 Local Models → Explore。
3. 搜索 `Qwen3.5-4B`。
4. 选择 GGUF 格式及 `Q4_K_M` 量化版本。
5. 确认模型来源为 `lmstudio-community/Qwen3.5-4B-GGUF`，然后下载。
6. 下载后在 Settings → Local Models → Library 确认模型出现在本机列表。
7. 新建 Bionic Session，在模型选择器中选 Local，并选择刚下载的模型。

模型资料：
- 模型页：https://lmstudio.ai/models/qwen/qwen3.5-4b
- GGUF 仓库：https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF
- Q4_K_M 权重文件约 2.71 GB（以实际下载页面显示为准）。

本轮只做文本问答，不需要额外下载视觉投影文件。权重大小不等于运行时总内存；KV Cache、CUDA context、计算缓冲区、Windows 和文档处理还会占用内存。

## 4. Runtime 与驱动兼容性检查

1. 在 Bionic Settings → Runtime 中查看已安装/可下载的 llama.cpp Runtime。
2. 让 Bionic 显示并选择适用于 Windows NVIDIA GPU 的兼容 Runtime；不要自行猜测 CUDA 版本或安装 CUDA Toolkit。
3. 本机 Driver 为 546.30，nvidia-smi 显示 CUDA 12.3。Runtime 的具体 CUDA 构建和最低驱动要求需要按 Bionic 实际显示的信息判断。
4. 如果 Bionic 提示 Driver 过旧、CUDA 不兼容或 Runtime 安装失败，先停止，把完整报错和 Runtime 名称/版本发回；不要立即升级驱动。
5. 首轮加载从 4K Context 开始。若 Bionic 的 Load Settings 可配置 GPU Offload，先 Auto；如果只显示自动配置，保持默认并记录。
6. 4K 基础问答稳定且显存/系统内存有余量后，再测试 8K Context。
7. 若 OOM：先降低 Context，再降低 GPU Offload / GPU Layers；允许部分层留在 CPU。不要立即换模型或修改系统设置。

当前阶段不需要单独安装 CUDA Toolkit、Python RAG 框架、向量数据库或额外 GPU SDK。

## 5. 基础问答 Smoke Test

新建一个干净 Session，确认模型来源标记为 Local，然后依次测试：

**测试 A：概念**

> 请用中文解释 CUDA 中 Thread、Warp、Block 三者的关系。若题目没有给出 Warp 大小，回答时要指出哪些内容依赖具体硬件架构。

**测试 B：简单计算**

> 一个 Warp 有 32 个 Lane，每个 Lane 读取一个 4-byte float，地址连续且按 32-byte 对齐。若按 32-byte transaction 统计，需要多少个 transaction？请写出计算过程。

**测试 C：不确定性**

> 如果没有给出 GPU 架构、Warp 大小和内存事务粒度，能否直接断言一次 Global Memory 访问固定需要 4 个 32-byte transaction？请说明条件。

另开 PowerShell 观察显存：

```powershell
nvidia-smi -l 1
```

测试结束按 Ctrl+C 停止。记录：
- Bionic 版本；
- 模型名称、量化、Runtime 名称/版本；
- Context Length；
- 模型加载前后 VRAM / RAM；
- 加载时间、首 Token 延迟和大致生成速度；
- A/B/C 是否正常，是否发生 OOM 或报错。

## 6. 使用课程 System Prompt

基础 Smoke Test 通过后，将 [LOCAL_EXAM_ASSISTANT_PROMPT_v0.1.md](LOCAL_EXAM_ASSISTANT_PROMPT_v0.1.md) 粘贴到该 Session 的系统提示词/Instructions 设置中。若 Bionic 当前 Session 没有独立 System Prompt 栏，可以作为首条固定指令发送；正式三轮评测中必须保持同一版本。

本地考试助手提示词要求：
- 教师资料优先；
- 区分课堂依据、外部补充、推断和模型背景知识；
- 不编造文件名、页码和教师原话；
- 查资料与解题分开组织；
- 没有证据时明确说未找到。

## 7. 首轮文档工作流测试

Bionic 的 Work Project 面向研究、写作和复杂文档工作，可作为第一轮本地文档问答入口；但不能预先假定它的引用页码等同于严格 RAG 页码索引。

基础模型测试通过后：
1. 新建一个专门的考试复习 Work Project。
2. 只导入一份知识笔记和一份课程 PDF，例如 `周05.pdf`；不要导入答案文件或整个项目目录。
3. 确认 Session 选择的是 Local 模型，不是 Cloud。
4. 询问：“请根据周05.pdf 第32–35页解释 coalesced 与 uncoalesced load，并给出可核对的来源页码。”
5. 检查模型是否引用真实页码、是否将外部知识误写成课堂原文。

若 Bionic 无法稳定给出可核对页码，再评估传统 LM Studio 的 Chat with Documents，或开发独立本地全文索引/RAG。不要为了追求界面功能而提前增加复杂依赖。

## 8. 何时下载对照模型

只有当 Qwen3.5-4B 出现明显内存压力、速度过慢或回答质量不适合本任务时，再下载：
- `Qwen3-4B-Instruct-2507`
- `Q4_K_M`
- 约 2.5 GB
- 模型页：https://lmstudio.ai/models/qwen/qwen3-4b-2507

对照时保持相同 Context、尽可能相同 Runtime、同一批测试题和同一评分标准。

## 9. 离线验收前置条件

暂时不要断网。先确保以下项目都已下载并可本地使用：
- Bionic 安装包；
- Qwen 模型权重；
- Bionic 所需 llama.cpp Runtime；
- 若后续自建 RAG 使用独立 Embedding 模型，也必须下载；
- 课程 PDF、知识笔记和本地索引；
- 最终 System Prompt 与模型配置。

完成后再断网、重启并复测。离线测试时必须确认 Session 使用 Local 模型；不要选择 Cloud / Remote，也不要依赖联网搜索、连接器或在线 API。

## 10. 本轮需要回报的最少信息

先完成当前这一步即可：
- Bionic 是否成功安装并打开；
- Bionic 版本号；
- Settings 中是否能看到 Local Models 与 Runtime；
- Runtime 页面列出的 llama.cpp 版本/可选项（截图或文字均可）。

先不要下载多个模型，也不要升级驱动。确认 Runtime 后再下载 Qwen3.5-4B Q4_K_M。


## 11. Bionic 网络故障排查（根据 2026-12-05 截图新增）

用户后来确认 Chrome/Edge 可以打开 Hugging Face 与 LM Studio 官网。当前没有证据证明香港出口 IP 被 Bionic 官方封锁；Bionic 文档也未说明香港地区限制。仍不能排除特定 CDN / Xet 下载节点的网络路由问题。

用户截图显示：
- Runtime：0 installed engines；CUDA llama.cpp (Windows) v2.86.0（632.06 MB）可下载；另有 Vulkan 和 CPU 选项。RTX 3060 首选 CUDA，不需要同时下载 Vulkan/CPU。
- Explore：显示 Network connection failed、Loading download options，以及 Hugging Face search failed。当前显示的 Qwen3.8 27B 是 Staff Pick，不是本项目目标模型；不要下载 27B。

官方说明：模型搜索会请求 huggingface.co；模型下载和 Runtime 下载也都需要网络。已下载模型的本地推理、文档 RAG 和本地服务器可离线运行。参考：https://lmstudio.ai/docs/app/offline

诊断顺序：
1. 先在同一台电脑的 Chrome/Edge 打开 https://huggingface.co 和 https://lmstudio.ai，确认浏览器是否都能正常加载。
2. 若浏览器也打不开，先检查当前网络、DNS、VPN/代理和防火墙；不要在 Bionic 内反复重试。
3. 若浏览器能打开而 Bionic 仍失败，重点检查 Bionic 是否使用了当前代理。若用户仍使用 Clash Verge Rev，确认 Clash 正在运行、System Proxy 已启用，且规则没有将 huggingface.co / Hugging Face 下载 CDN / lmstudio.ai 错误地直连或拦截。
4. 记录 Bionic 版本号，以及 Clash Verge Rev 当前 HTTP 代理端口；先不要写入永久环境变量。必要时可用一次性 PowerShell 环境变量启动 Bionic，让应用继承代理；具体命令需按实际端口确认后再给出。
5. 不要设置 NODE_TLS_REJECT_UNAUTHORIZED=0，不要关闭 HTTPS 证书验证；不要随意添加第三方证书或修改系统证书库。
6. 网络通后，先下载 CUDA llama.cpp (Windows) v2.86.0；再从 Explore 搜索 Qwen3.5-4B 并选择 GGUF Q4_K_M。若 Bionic 的模型搜索仍失败，可评估浏览器下载官方/可信 GGUF 后本地导入，但先验证文件来源、完整性和 Bionic 支持的导入方式。

当前未运行任何本机网络诊断，也未下载 Runtime 或模型；截图只证明 Bionic 当前请求失败，不足以区分全局断网、代理未被应用继承、DNS/防火墙拦截或 TLS 证书问题。


## 12. Bionic Explore 失败时：浏览器直下模型（2026-12-05）

用户截图显示 Bionic Explore 无法连接 Hugging Face，但 Chrome/Edge 可以打开 Hugging Face 和 LM Studio 网站。可以绕过 Bionic 的搜索目录，先通过浏览器下载模型文件：

- 仓库：https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF
- 精确文件（固定 revision，推荐）：https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF/resolve/e52a809eba94f740f51bdd80a73f189d06ac9347/Qwen3.5-4B-Q4_K_M.gguf
- Revision：e52a809eba94f740f51bdd80a73f189d06ac9347。固定 revision 避免 main 分支后续变化。
- 文件名：`Qwen3.5-4B-Q4_K_M.gguf`
- 大小：约 2.71 GB
- SHA256（Hugging Face 文件页提供）：`25082a7dd3776cc3c741c6347d3bd04523f05796607b3fbc32fa3a25dfa1418c`
- 首轮只需要文本 GGUF；不要下载同仓库的 `mmproj-Qwen3.5-4B-BF16.gguf`（676 MB），因为当前目标不是视觉问答。

下载后可在 PowerShell 验证：

```powershell
Get-FileHash "E:\AI\Models\Qwen3.5-4B-Q4_K_M.gguf" -Algorithm SHA256
```

注意：下载到任意目录并不自动代表 Bionic 已导入该模型。LM Studio 传统应用官方文档支持用 `lms import <path-to-gguf>` 导入外部 GGUF，或按 `~/.lmstudio/models/<publisher>/<model>/<file>.gguf` 目录结构放置；但当前 Bionic 官方文档尚未明确说明外部 GGUF 的手动导入流程。不要在确认 Bionic 的模型目录/导入入口前自行移动大文件。下载完成后先打开 Bionic → Settings → Local Models → Library，查看是否有导入/扫描/打开模型目录选项，并把界面截图发回。

官方通用导入说明：https://lmstudio.ai/docs/app/advanced/import-model
Bionic 本地模型说明：https://lmstudio.ai/docs/bionic/models/download-local-models

重要：手动下载 GGUF 只解决模型文件获取，不会安装 CUDA llama.cpp Runtime。Bionic 仍需一个兼容 Runtime 才能加载和推理。Runtime 下载仍失败时，单独排查 Bionic 代理继承或官方 Runtime 下载源；不要把“模型文件已下载”记为“模型已运行”。

## 13. 香港出口 / 浏览器与 Bionic 网络路径区分（2026-12-05）

- 用户说明当前网络出口使用香港 IP；Chrome 可以打开 huggingface.co 与 lmstudio.ai。
- 目前没有官方证据显示 LM Studio Bionic 在香港 IP 下存在地区性封锁；Bionic 文档也未说明香港地区限制。仍不能排除特定 CDN / Xet 下载节点的网络路由问题。
- 不能从“浏览器能打开 huggingface.co 首页”推出模型文件下载一定可用。Hugging Face 官方说明，模型文件下载会从 huggingface.co 重定向到独立的 Xet / CDN 域名；只允许 huggingface.co 不足以保证文件下载成功。
- 官方下载端点参考（HTTPS/443）：huggingface.co、cas-server.xethub.hf.co、cas-server.xethub-eu.hf.co、transfer.xethub.hf.co、transfer.xethub-eu.hf.co、us.aws.cdn.hf.co、us.gcp.cdn.hf.co、cdn-lfs-us-1.hf.co、cdn-lfs-eu-1.hf.co。具体列表可能更新，必要时以 Hugging Face 最新文档为准。
- 当前区分实验：先让用户用 Chrome 下载固定 revision 的 Qwen3.5-4B GGUF。若下载成功，说明浏览器路径到该文件存储/CDN可用，Bionic Explore 失败更偏向 Bionic 应用自己的代理/请求/目录加载路径；若下载卡住或失败，检查浏览器下载错误与最终重定向域名，再判断是否为 Xet/CDN 路由问题。
- 这一步只下载模型文件，不等于 Bionic 已识别模型，也不等于 CUDA Runtime 已安装。下载后校验 SHA256；再查看 Bionic Settings → Local Models → Library 是否索引。官方 Bionic 文档没有明确描述手动导入任意外部 GGUF 的步骤，不能保证下载后会自动出现。
- 目前尚未确认用户已经开始或完成下载，Runtime 也未安装、模型尚未推理。
- 参考：Bionic 下载说明 https://lmstudio.ai/docs/bionic/models/download-local-models；Hugging Face 下载代理/CDN说明 https://huggingface.co/docs/hub/en/models-downloading
