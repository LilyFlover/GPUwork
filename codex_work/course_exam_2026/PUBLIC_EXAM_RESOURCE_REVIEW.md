# 国科大《GPU架构与编程》公开期末资料检索报告

- 检索日期：2026-12-05（Asia/Shanghai）
- 课程：国科大《GPU架构与编程》（2026–2027 秋季学期）
- 检索目标：历年原题/回忆题、教师公开提示、往届学生题库与可复用复习资料
- 结论状态：首轮公开检索完成；未找到可核验的完整历年期末原卷或教师标准答案。

## 1. 结论摘要

1. **目前没有找到可公开核验的完整国科大《GPU架构与编程》历年期末试卷 PDF、完整题干及教师标准答案。**这表示本轮公开检索未找到，不代表校内或同学私有资料不存在。
2. **已确认一条直接的教师考试提示：期末有 4-Lane SIMT 手算题。**来源是赵地老师 Gitee 账号下的 NutShellGPUbackend 指导文档 GuidanceHW2Basic.md §4.1，原文将 RTL_NUM_LANES=4 说明为“与期末考试 4-lane 手算题同构”。
3. NutShellGPU 的 03_NSM_SIMT核心微结构.md §4.7 给出相配套的 4-lane 嵌套分支/SIMT Stack 路径示例，可作为手算训练依据；但它是教学模拟器的强制测试用例，不是已公开的期末原题。
4. 找到一个非常相关的 2025 秋季往届学生项目 GPU-Tutor，包含大规模 GPU 问答语料和模型评测题集。它有复习价值，但没有证据证明其中题目是教师原题；应标为 STUDENT_PROJECT，不能标为 TEACHER。

## 2. 教师公开来源：最强考试证据

### 2.1 教师 Gitee 账号

- 账号主页：https://gitee.com/gpuap
- 主页显示账号名称为“GPU架构与编程-赵地”，公开仓库为 NutShellGPUbackend 与 NutShellGPU 两个。
- NutShellGPU：https://gitee.com/gpuap/nutshellgpu
- NutShellGPUbackend：https://gitee.com/gpuap/NutShellGPUbackend

### 2.2 期末 4-Lane 手算题

- 直接来源：https://gitee.com/gpuap/NutShellGPUbackend/blob/main/GuidanceHW2Basic.md
- 位置：§4.1 参数说明。
- 已通过教师 Gitee 页面及 raw Markdown 复核；文件页标记 Zhao Di authored，当前文档提交为 `e421ac74464dc7ecdbbe209c887dd1d2b56c0e23`。
- 教师原文：`RTL_NUM_LANES=4：SIMT 宽度 4，与期末考试 4-lane 手算题同构。`
- 证据等级：**TEACHER_EXAM_HINT（教师明确考试提示）**。
- 能够确认：应专项练习 4 个 Lane 的 SIMT 执行手算。
- 不能确认：完整题干、分值、分支结构、栈深度、寄存器值或评分细则。

对应学习来源：
- https://gitee.com/gpuap/NutShellGPU/blob/master/NutShellGPU_spec/03_NSM_SIMT核心微结构.md
- 位置：§4.7，4-lane 嵌套分支/SIMT Stack 示例。
- 已通过教师 Gitee raw Markdown 复核：教材图 3.2/3.3/3.4 的路径为 A/1111 → B/1110 与 F/0001 → 内层 C/1000、D/0110 → E 会合 → G 全会合。
- 证据边界：这是模拟器规格中的强制测试例，不是期末原题；HW2 的 SIMT Stack Depth=8 也只是作业规格，不能推断考试固定使用深度 8。

推荐把这一提示转成专门的手算练习：每一步列出 PC、Active Mask、待执行路径、SIMT Stack 内容、Push/Pop 和最终 Reconvergence。题目参数必须写明，不把模拟器所有实现细节当作考试固定条件。

## 3. 往届学生项目：GPU-Tutor（高价值候选题库）

- 仓库：https://github.com/Juneh01/GPU-Tutor
- 项目自述：2025 年秋季国科大《GPU架构与编程》课程项目。
- README 描述：以 Qwen3-0.6B 为基础模型，使用 SFT+DPO 和多索引 RAG；知识库包含 Course Q&A、CUDA 文档、Triton 教程、TileLang/PTX 文档。
- README 报告 `rag_qna` 约 8,000 chunks；仓库 `data/processed_dataset_converted.json` 实际有 8,140 条记录。
- 这是学生项目与自建评测资料，不是教师发布的试卷。

### 3.1 可见问答/评测文件

| 文件 | 记录数 | 观察与边界 |
|---|---:|---|
| `data/test_dataset_base.json` | 105 | 每条含 instruction/input/output，可作为基础问答评测候选 |
| `data/test_dataset_bonus.json` | 191 | 每条含 instruction/input/output，可作为拓展问答评测候选 |
| `data/test_ground_truth_base.json` | 100 | 另一组带参考输出的评测样本；与 base test_dataset 的题干无精确重合 |
| `data/test_ground_truth_bonus.json` | 95 | 另一组带参考输出的评测样本；与 bonus test_dataset 的题干无精确重合 |
| `data/processed_dataset_converted.json` | 8,140 | 大规模处理后 Q&A 语料；来源与去重质量需抽样审查 |
| `data/doubao_generated.json` | 695 | 明确标注为 Doubao 生成的数据 |

数据审计补充：
- 13 个 `data/qna/doubao_bonus_*.json` 分章文件合计 695 条，与 `data/doubao_generated.json` 的 695 条记录逐条完全相同；不得重复计为 1,390 条。
- `test_dataset_base` 与 `test_ground_truth_base` 题干集合交集为 0；bonus 两组也为 0。它们是不同评测集，不是同一批问题的题目/答案拆分。
- `generate_predictions_batch.py` 会将所选 JSON 中每条记录的 `output` 作为该条预测的 ground_truth；`evaluate_local.py` 用 ROUGE-L 评估。因此这些文件是项目自建的问答评测数据，不是可确认的历史考试卷。
- README 的 2025 课程身份、文件名和评测代码均不能证明题目来自教师考试；题目来源应保持 STUDENT_PROJECT / UNVERIFIED，逐条筛选后才可纳入我们的练习库。

### 3.2 仓库 docs 目录

`docs/` 中可见的文件包括：
- `2025《GPU架构与编程》大作业二评测系统.pdf`
- `2025课程大作业二.pdf`、`2025课程大作业二(1).pdf`、`2025课程大作业二补一.pdf`
- `GPU架构与编程课程大作业展示PPT-Arthur.pptx`

这些是课程大作业二及项目展示材料，不是期末试卷。适合作为课程项目/模拟器背景材料，不应标为考试原题。

### 3.3 复用建议

- 先抽样检查基础题和拓展题的准确性、重复率、是否超出 2026 秋季大纲、是否含过时 CUDA 语义。
- 只把经过审核的题干复制到 questions/，来源标为 `STUDENT_PROJECT`，保留原仓库、文件路径、commit/file SHA 和访问日期。
- 对应参考答案放入 `answer_key_private/`，不得进入模型语料或 RAG 索引。
- 不建议直接把 8,140 条 Q&A 全量塞入首轮 RAG；先筛选与当前大纲相关的题目，并对旧版本参数、错误表述和重复问答做审查。
- 许可证存在仓库内部不一致：LICENSE 文件正文是 Apache-2.0，但 README 的 License 段落称 MIT（页面徽章/元数据也出现不同标记）。在作者澄清前，不据此推断数据集及嵌入资料的再分发权限；首轮只登记链接，不整包复制。

## 4. 其他公开学生项目（仅作课程实践参考）

- 2024 PointNet CUDA 大作业：https://github.com/Soappyooo/pointnet_cuda_eval
- 2024 PointNet Triton 大作业：https://github.com/Soappyooo/pointnet_triton_train
- 两者明确标注为 2024 年课程大作业一/二，包含 CUDA/Triton 实现和优化经验；不是期末考试试卷。

## 5. 官方课程信息与版本边界

- UCAS 公开课程大纲：https://jwba.ucas.ac.cn/sc/course/courseplan/246465，课程代码 180086085404P3003H，课程名 GPU架构与编程，主讲教师赵地；公开大纲涵盖 GPU 体系结构、编程模型、CUDA、CUDA 优化、SIMT 核和存储系统。
- 2026–2027 秋季课程时间表：https://jwba.ucas.ac.cn/sc/course/coursetime/313709。
- 2026 秋季用户提供的课程大纲和课堂讲义仍是本项目考试范围的首要依据；旧版公开课程大纲和 2025 学生项目只能作历史/补充参考，不能覆盖当前课程新加入的 Triton、TileLang、CANN、LLM 等教学内容。

## 6. 未纳入的搜索结果

- 搜索中出现一份《GPU程序设计 2025 年春期末考试回忆版》，但其公开归档路径为 `nku-sms-exams`，课程名称也不是本课的《GPU架构与编程》，没有证据表明它属于国科大赵地老师的课程，因此不纳入本课程真题。
- 通用 GPU interview/exam question banks 可以作为概念练习来源，但不是国科大课程真题，不能混入 TEACHER 题目统计。

## 7. 当前判断与下一步

### 已确认
- 教师直接提示：期末 4-Lane SIMT 手算题。
- 已找到对应的教师 4-lane 嵌套分支/SIMT Stack 学习示例。
- 已找到 2025 秋季同课程学生项目 GPU-Tutor 和其公开问答/评测数据。

### 尚未取得
- 可核验的完整历年期末原卷。
- 教师正式公布的考试题干、标准答案和评分细则。
- GPU-Tutor 数据集中各题的教师来源证明。

### 建议执行顺序
1. 先把 4-Lane SIMT 手算作为第一优先级专题，扩展练习但明确标为 GENERATED，而不是原题。
2. 从 GPU-Tutor 105/191 两组自建评测题中筛选与当前大纲一致的题目，先做人工正确性审查。
3. 对 8,140 条问答语料只做抽样和去重评估，不在模型首测前全量导入。
4. 若之后取得师兄师姐保存的原卷或教师发放的复习题，单独建立 TEACHER 类来源记录，并核对年份、课程版本和答案来源。

## 8. 本次核查的 GitHub 文件身份

GPU-Tutor 仓库检索时的 HEAD commit：`ae5781843bc127785f68bde2c824c4f76ecb98ab`。

| 文件 | Git blob SHA |
|---|---|
| `data/test_dataset_base.json` | `b575439e481c92e02babb540f3d72b3f4e308865` |
| `data/test_dataset_bonus.json` | `42645c2d5c902bb030e798af881f32bfb7423339` |
| `data/test_ground_truth_base.json` | `ec15756a8ab277e23411be79f4d04d639b9d1c95` |
| `data/test_ground_truth_bonus.json` | `f1194d9099598fcc848c6c0e14b37b2ecc237dd3` |
| `data/processed_dataset_converted.json` | `c1651eac71f73d5a81f3b528c9de9fd17b7dde44` |
| `data/doubao_generated.json` | `d6e81b9fcc389b05875878df2823b52923c29a0e` |

检索范围为公开网页、UCAS 教务页面、教师 Gitee 主页/项目入口、GitHub 公开仓库和学生项目。未访问校内 LMS、私人群聊、未公开网盘或用户无权访问的资料。
