# GPU 期末离线 AI：Bionic 本地 GGUF 识别

- 日期：2026-12-06（Asia/Shanghai）
- 任务：[GPU-EXAM-KB-2026](../../course_exam_2026/TASKBOOK.md)

## 实际观察

- 用户的 Windows 截图显示 `E:\0_Venus\local_models\Qwen3.5-4B-Q4_K_M.gguf` 已存在，资源管理器显示 2,644,057 KB（约 2.52 GiB），与固定 revision 的发布大小按 KiB 向上取整一致。文件哈希待用户在本机验证。
- Bionic Library 中 Models directory 指向 `E:\0_Venus\local_models`，显示 `Showing 0 models`。GGUF 直接放在该目录根层。
- 上轮 Runtime 截图显示 0 个已安装引擎。本轮没有新的 Runtime 或推理证据。

## 排查顺序

1. 在本机用 `Get-FileHash -Algorithm SHA256` 验证模型。固定 revision 的 SHA256 为 `25082a7dd3776cc3c741c6347d3bd04523f05796607b3fbc32fa3a25dfa1418c`。参见 [发布文件](https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF/blob/e52a809eba94f740f51bdd80a73f189d06ac9347/Qwen3.5-4B-Q4_K_M.gguf)。
2. 按 LM Studio 导入文档的 `<publisher>/<model>/<file>.gguf` 目录层级，在既定模型根目录中建立同盘硬链接 `E:\0_Venus\local_models\lmstudio-community\Qwen3.5-4B-GGUF\Qwen3.5-4B-Q4_K_M.gguf`，保留原始文件。完全退出并重新打开 Bionic，复查 Library。此层级由 [LM Studio 桌面版导入文档](https://lmstudio.ai/docs/app/advanced/import-model) 确认，[Bionic 文档](https://lmstudio.ai/docs/bionic/models/download-local-models) 尚未明确外部文件导入保证，是否索引以本机结果为准。
3. 查看 Settings → Runtime，安装兼容的 Windows llama.cpp 引擎。先试 CUDA；如明确报驱动不兼容，可尝试界面列出的 Vulkan 引擎。用 Local 模式、4K Context（若可配置）做首次推理。
4. 若模型仍未列出，或 Runtime 安装失败，分别记录 Library、Runtime 的状态或完整报错。传统 LM Studio 可复用该 GGUF，并有文档明确支持手动导入。

首测通过后，用一份知识笔记和一份课程 PDF 核对回答页码，然后执行现有 10 题三轮评测与断网重启验收。

## 用户实机回报（同日）

- Library 显示 `Showing 1 model`，条目为 Qwen3.5 4B、GGUF、Q4_K_M、2.71 GB，模型目录保持 `E:\0_Venus\local_models`。
- Runtime 显示已安装 5 engines / 3 frameworks，GGUF 选中 CUDA llama.cpp (Windows) 2.86.0。
- 已确认 Library 索引和 Runtime 选择。截图未显示 SHA256、模型加载、设备分配或生成结果，继续做 Local 首测。
- 首测用样板题 Q04 访存合并，Context 如可配置则设为 4096。测完基础问答后，再核对课程 PDF 的文件名与页码，并做断网重启验收。
