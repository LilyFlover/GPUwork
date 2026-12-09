# GPU 期末离线资料库 — 本地原始讲义语料 v0.1.0

- 日期：2026-12-09（Asia/Shanghai）
- Task ID：GPU-EXAM-KB-2026
- 范围：只处理用户在当前 Project 上传的课程 PDF；不改 GPU MNIST/CUDA 工程、模型、数据或历史实验。

## 已完成

- 检查 10 份上传 PDF：9 份与《GPU架构与编程》相关，1 份《01-背景介绍.pdf》是具身智能主题，排除出活动语料。
- 将 9 份课程 PDF 原件复制到本地离线包 `source_pdfs/`，逐份 SHA256 与当前附件核对，9/9 一致。
- 使用 `pdftotext -layout` 按 PDF 物理页提取文本，保留每页的显式页码标记。
- 建立逐页 JSONL 与 SQLite FTS5 trigram 索引，并提供 Python 标准库搜索工具；中文关键词有别名扩展，SQLite trigram 不可用时可回退 JSONL 扫描。
- 建立知识域—PDF 页码主索引、源文件 manifest、SHA256SUMS 和本地 System Prompt 副本。
- 独立评分答案、evaluation 文件和评测题集均未进入本地模型语料包。

## 资料统计

- 纳入课程 PDF：9 份。
- 原始 PDF 页数：1,308 页；逐页索引记录：1,308 条。
- 11周2.pdf 当前原件实际为 347 页；旧 GitHub 清单记为 346 页，本次按当前 PDF 元数据修正。
- 新增 `13、14周.pdf`：99 页，封面为“第十三、十四课：GPU架构简介（四）”，内容涉及 First-Level Memory Structures、Scratchpad/L1、On-Chip Interconnection Network、Memory Partition、L2 Cache。它不能直接替代仍缺失的 NVIDIA 大模型 GPU 编程原版讲义。
- 排除 `01-背景介绍.pdf`：具身智能主题，与本课程无直接关系。

## 本地交付物

- Archive：`GPU_Exam_Knowledge_Base_2026-12-09.zip`
- Size：36,188,714 bytes
- SHA256：`9027d7f75a4d702f660abb3812ee9ac03cfa47556976bdd7383dd990c09916fa`
- ZIP 完整性：PASS（30 个文件）
- PDF 原件哈希：9/9 与上传附件一致。
- SQLite/JSONL 检索冒烟测试：`访存合并`、`SIMT Stack`、`OpenCL`、`Active Mask`、`Triton` 均有命中；JSONL fallback 的中文检索也通过。
- 搜索命中返回原始 PDF 文件名和 PDF 物理页码。

## 限制与未完成

- `pdftotext -layout` 不是 OCR，不能完整提取图表、截图、图片公式和所有版面。搜索命中后必须回看 `source_pdfs/` 对应原始页。
- Bionic 对本包 TXT 文档的导入、页码保留尚未在用户 Windows 本机实测。
- Qwen3.5-4B 的首次 Local 推理、文档问答和断网重启仍待用户本机验证。
- 本版本地包优先完成教师 PPT 原始资料层；GitHub 中已有 10 份知识笔记、教师 Gitee 规格文档仍在各自仓库登记，尚未合并进此 ZIP。
- 原始教师 PDF 未上传到 GitHub；当前包仅作为用户本地离线资料交付，未改变仓库中的 PDF 分享权限边界。

## 下一步

1. 用户将 ZIP 解压到本地固定目录。
2. 先用 `python tools\search_kb.py "访存合并"` 验证独立全文检索。
3. 在 Bionic 中只试导入 `bionic_import/周05.txt`，确认能否保留 `PDF PAGE` 页码标记；不可靠则继续使用随包提供的离线搜索工具。
4. 后续再将已审阅的 GitHub 知识笔记与精选教师公开 Gitee 文档增量纳入本地语料；答案隔离规则不变。
