# 原始资料清单与缺口

本清单记录本轮可见的 9 份 PDF。原件目前是当前 ChatGPT Project 对话附件；**本轮尚未将 PDF 二进制文件提交到 GitHub**。GitHub 中的文档只保存清单、知识地图和任务交接，不能据此声称原始 PDF 已归档进仓库。

## 一、已取得文件

| 文件名 | 页数 | 主题 | 处理状态 |
|---|---:|---|---|
| 02周-2026秋.pdf | 72 | 课程介绍、GPU 简介、课程大纲、考试信息 | 纳入课程事实来源 |
| 03周.pdf | 104 | 第二课：GPU 架构简介 | 纳入 |
| 04周.pdf | 134 | 第三课：CUDA 编程（一） | 纳入 |
| 周05.pdf | 89 | 第四课：CUDA 编程（二） | 纳入；访存合并重点页 31–40 |
| 周07.pdf | 155 | 第六课：CUDA 编程（四） | 纳入 |
| 周08.pdf | 117 | 第七课：大模型的 GPU 编程 | 纳入 |
| 9-10周.pdf | 191 | 第八、九课：GPU 架构简介（二） | 纳入 |
| 11周2.pdf | 346 | 第十、十一课：GPU 架构简介（三） | 纳入 |
| 01-背景介绍.pdf | 34 | 具身智能背景及趋势 | 与 GPU 课程大纲无直接关系，隔离，不进入题库 |

共取得 8 份 GPU 课程相关讲义；另有 1 份主题不匹配文件。文件页数以当前附件读取结果为准。

## 二、重要页码索引

| 文件 | 页码 | 内容 |
|---|---:|---|
| 02周-2026秋.pdf | 5–6 | 课程周次与内容大纲 |
| 02周-2026秋.pdf | 18–19 | 期末考试时间、形式和课程评分比例 |
| 02周-2026秋.pdf | 16 | CANN 编程参考资料入口 |
| 03周.pdf | 2–3 | GPU 架构主题与《General-Purpose Graphics Processor Architectures》参考书 |
| 04周.pdf | 2 | PMPP 第 3 版参考书信息 |
| 04周.pdf | 7 起 | CUDA C、CUDA 并行模型与内存/数据局部性 |
| 周05.pdf | 2–3 | Warp、线程执行效率、访存性能、Stencil |
| 周05.pdf | 22–40 | DRAM 带宽与 Memory Coalescing；第 31–40 页为连续的访存合并讲解 |
| 周07.pdf | 2–3 | OpenCL、OpenACC、OpenMP、MPI 等主题 |
| 周07.pdf | 148–154 | PMPP 参考书与课程总结目录 |
| 周08.pdf | 2–4 | Triton、TileLang、cuTile 及参考资料 |
| 9-10周.pdf | 2 | One/Two/Three-Loop、SIMT Stack、Warp Scheduling、Scoreboard、Operand Collector、Instruction Replay |
| 11周2.pdf | 2 | Branch Divergence、Warp Compaction、Scalarization、Register File Architecture |

## 三、尚未取得的课程材料

- CUDA 编程第 5 课（课程周次 6）。
- 第 11–12 周国产 GPU/CANN 课程讲义。
- 第 13–14 周 NVIDIA 大模型 GPU 编程原版讲义。
- 第 15 周总复习课件或复习提纲。
- 教师单独发布的习题集、作业题和标准答案。
- 历年期末试卷、评分细则（若有）。

当前文件中没有可确认的独立教师标准答案。不要把模型生成的答案标记成教师答案。

## 四、原始 PDF 入库说明

建议原始文件放在本目录下的 source_pdfs/，文件名保持不变。上传前先确认 GPUwork 仓库的可见性与课程讲义的分享权限；未经许可，不要把教师内部材料公开到 Public 仓库。

上传入口和文件列表见 [source_pdfs/README.md](source_pdfs/README.md)。

## 五、题库来源标记

每道题至少标记以下来源类型之一：

- TEACHER：教师讲义、习题或试卷中的原题。
- TEXTBOOK：教材习题或基于教材内容改编。
- OFFICIAL：根据厂商官方文档编写。
- RESEARCH：根据论文或研究资料编写。
- GENERATED：为覆盖大纲而自拟的练习题。

教师原题与自拟题不得混在一起统计。教师答案、独立参考答案和模型作答分开保存。