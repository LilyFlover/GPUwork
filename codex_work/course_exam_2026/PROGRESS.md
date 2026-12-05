# GPU 期末离线 AI 知识库 — 进度看板

- Task ID：GPU-EXAM-KB-2026
- Owner：用户
- 最近更新：2026-12-05（Asia/Shanghai）
- 进度口径：只记录有文件或测试证据的完成项；不以主观百分比代替验收。

## 当前总览

**状态：资料整理与知识样板阶段；尚未进入本地模型部署。**

| 阶段 | 状态 | 当前证据 / 下一步 |
|---|---|---|
| Phase 0 课程范围与材料盘点 | 已完成初版 | SYLLABUS_MATRIX.md、MATERIALS_INVENTORY.md；仍有讲义/教师习题缺口 |
| Phase 1 外部资料登记 | 持续补充 | SOURCE_REGISTER.md、REPOSITORY_REGISTER.md；Gitee 教师文档与关键 RTL 教学注释首轮已读 |
| Phase 1A 教师文档、关键 RTL 注释与课堂页码映射 | 首轮完成 | TEACHER_NOTES_EXAM_MAP.md v0.3；关键 RTL 注释与 SIMT 课堂页码已映射，剩余 RTL/模拟器/PR 评论待核查 |
| Phase 2 知识笔记 | 进行中 | knowledge/memory_coalescing.md v0.1；knowledge/simt_branch_reconvergence_4lane.md v0.1；实现一致性仍待核查 |
| Phase 3 十道测试题与独立答案 | 未开始 | 等待教师习题/答案；先完成教师来源核查 |
| Phase 4 LM Studio 本地模型样板 | 未开始 | Qwen3.5-4B 4-bit 首测，Qwen3-4B 对照；尚未本机验证 |
| Phase 5 断网重启验收 | 未开始 | 需要模型、Embedding、Runtime、语料索引全部本地化后验收 |

## 本轮完成（2026-12-05）

- 检查教师 Gitee 的 NutShellGPU 和 NutShellGPUbackend 仓库入口及主要教学文档。
- 确认 HW2 指引有一条直接考试提示：4-lane SIMT 宽度与期末 4-lane 手算题同构。
- 将该提示与 NutShellGPU 03 册的 4-lane 嵌套分支/SIMT Stack 示例关联。
- 初步提取线程层次、线性索引、同步边界、Warp 调度、Scoreboard、Operand Collector、Coalescing 和 Shared Bank Conflict。
- 区分 HW1/HW2 作业要求与期末明确提示；未把作业参数自动标成考试参数。
- 识别【F】是功能模拟器语义标记，不是考试重点标记。
- 识别 GPU加速实施手册.md 自身标记为教师/助教内部资料，决定不导入学生考试语料。
- 记录 NutShellGPU 项目简介“八册”与 README/实际目录“00–10 共 11 册”的不一致。

## 当前下一步（建议执行顺序）

1. **制作 4-lane SIMT 分支/再收敛知识条目**：以教师规格的 4-lane 例子为底稿，逐步列出 active mask、栈操作和路径恢复；明确这是自拟讲解，不是官方题解。
2. **完成第二轮交叉核对**：审阅剩余 RTL 与 C++ FuncSim/CycleSim，检查关键机制是否一致；再看公开提交差异和 PR/Issue 讨论，不碰标记为教师内部的手册内容。
3. **建立知识点—课堂讲义页码—Gitee 文件/章节三向映射**：确保每条知识既对齐考试大纲，也能追溯教师项目来源。
4. **补充教师习题与缺失讲义**：尤其 CUDA 第 5 课、CANN、大模型 GPU 编程、总复习和教师题目/标准答案。
5. **完成 10 题小样板**：教师题优先；答案单独保存，不进入模型语料；不足部分用 GENERATED 自拟题标识。
6. **再做 LM Studio 模型对照与离线验收**：不提前安装额外的 Gitee 项目构建工具链。



## 课堂 PPT 页码映射与 4-lane 专题（2026-12-05）

- 通过 Project Sources 重新读取并定位：
  - 03周.pdf pp.36–48：SIMT 核与 Per-Warp Reconvergence Stack；pp.46–47 的 T1–T4、PC/RPC/Active Mask 图示。
  - 9-10周.pdf pp.20–25：SIMT Stack、嵌套 CUDA C/PTX 示例、SIMT Stack operation、reconvergence point 与 IPDOM。
  - 周05.pdf pp.4–10：Warp 调度单位、Warp 内 SIMD 执行、Control Divergence 定义与示例。
  - 11周2.pdf p.26：per-warp SIMT Stack 的隐式同步/线程合并作用（研究方向背景）。
- 这些课堂例子与 Gitee 03 册 §4.7 的 A/B/F/C/D/E/G mask 路径不是同一组例子；不要混为一谈。
- 新建 knowledge/simt_branch_reconvergence_4lane.md v0.1：完成规格驱动的符号化推演、popcount 顺序、E/G 两级 join、R1/R2 答题模板与自测。
- 新发现的代码核查项：RTL op_advance 未显式实现 03 册 R2；C++/RTL 嵌套 SSY 的下层 nextpc 更新细节待确认；t_diverge.cpp 的嵌套测试在错误时也可通过。均为静态审阅结果，未运行/未修复。
- 下一步先把这些规格—实现差异核查清楚，再决定是否设计一个可执行的独立 4-lane 回归用例；未经授权不运行/修改教师仓库代码。

## 更新规则

- 用户每次发起本项目的新任务、上传新材料或要求检查进度时，更新本看板、任务书和 CHATGPT_LATEST.md。
- 每条新资料记录来源、版本/commit、访问日期、文件路径、页码/章节和 SHA256（能取得时）。
- 不进行未经要求的后台轮询；上游仓库变化在用户要求检查或开展下一轮审阅时核对。
- 原始资料、教师答案、学生知识笔记和模型索引分开管理；任何新增资料不得覆盖原始文件。

### 第二轮已读的关键 RTL 教学注释

- simt_stack.sv：IPDOM/post-dominator、SSY、分支路径串行执行、路径重排、嵌套再收敛与 pre-Volta SIMT deadlock。
- scoreboard.sv：追踪未完成目的寄存器，depvec==0 才可 issue；4 项/warp 与该模型 SP 4-cycle 延迟窗口的解释。
- operand_collector.sv：4-bank/8 collector 设计动机；寄存器 bank 冲突由 collector 延迟吸收，而 LSU 访存资源问题用 replay，其他 Warp 可继续。
- nsm.sv：明确标注教学 RTL 简化项（单 Warp 串行、无跨 Warp RR、BRA 不模拟分歧、L1D 未驱动等），不可当成完整架构行为。
- l1d.sv：accept/replay/miss 三态、非停滞接口、L1D 跨 NSM 一致性限制。
- dram_ctrl.sv：FR-FCFS、row hit 优先、Bank 状态和总线共享。
- PROGRAMMING_GUIDE.md：补充教材第 1/3/4 章交叉引用及 exec_mask = tos.mask & guard_mask & lane_valid 公式。
- 详细记录见 TEACHER_NOTES_EXAM_MAP.md §8–10。