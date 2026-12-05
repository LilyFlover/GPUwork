# Gitee 源码仓库离线资料入口

本目录用于保存经过筛选的课程 Gitee 项目资料副本或导出文本。不要直接把两个完整仓库和所有构建产物复制进 GPUwork；优先保存文档、规格书和少量与大纲相关的源代码。

## 已登记的上游仓库

- NutShellGPU：https://gitee.com/gpuap/nutshellgpu
- NutShellGPUbackend：https://gitee.com/gpuap/NutShellGPUbackend

详细说明见 [REPOSITORY_REGISTER.md](../REPOSITORY_REGISTER.md)。

## 推荐导入方式

1. 记录上游 branch 和 commit SHA。
2. 对主仓库 NutShellGPU，优先导入 NutShellGPU_spec/ 中的 00–10 规格书、README、CHANGELOG 和少量教学示例。
3. 对 NutShellGPUbackend，优先导入课程文档、Proposal、OpenROAD 方法学、GPU 加速实施手册、flow 脚本和与 NSM/Scoreboard/SIMT Stack 直接相关的 RTL。
4. 对源码建立相对路径、模块/函数名和行号索引。
5. 对嵌套的 NutShellGPUbackend/NutShellGPU/ 副本做去重或版本差异比较。
6. 对每次上游更新保存 commit、文件 SHA256 和变更记录。

## 不纳入默认索引

- OpenROAD/Yosys/Magic/Netgen/ORFS 等上游工具的全量源码。
- Sky130 PDK 工艺库和大型 GDS/LEF 等二进制文件。
- build、cache、node_modules、venv、仿真波形和无关大日志。
- 纯构建产物或重复的网表/GDS。

## 运行依赖

这里只做知识整理和检索，不需要安装 NutShellGPU 或 EDA 运行依赖。若要运行项目，先按 REPOSITORY_REGISTER.md 和各仓库当前 README 检查版本与环境；不要在考试知识库任务中擅自重跑课程大作业。

## Teacher annotations and exam relevance

Use [TEACHER_NOTES_EXAM_MAP.md](../TEACHER_NOTES_EXAM_MAP.md) for the extracted teacher emphasis, direct 4-lane final-exam clue, syllabus mapping, model-specific caveats, and exclusion of material marked teacher/TA internal. The current review is a first documentation pass; source comments and public review discussions remain to be inspected.