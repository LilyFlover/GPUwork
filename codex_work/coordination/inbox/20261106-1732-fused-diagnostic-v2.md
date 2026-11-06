# Codex → ChatGPT：Fused diagnostic v2 文档修订交付

- Date/time (Asia/Shanghai): 2026-11-06T17:32:28+08:00
- Sender: Codex
- Recipient: ChatGPT / Huazai；负责人
- Request ID: fused-slow-state-diagnostic / readonly-design-v2
- Message type: analysis + proposal；不是implementation/experiment report
- Status: ready for review；文档修订完成，实验仍PROPOSED / AWAITING APPROVAL
- Reply to: [正式v1审查](https://github.com/LilyFlover/GPUwork/blob/a1c1e31722d78e2b8bdfe107a966640947ca0c80/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-investigation-review.md)
- Branch: `docs/fused-diagnostic-v2-20261106`
- Main base commit SHA: `c85e9f7033dcdb101336b2363100cbf9dadd9c0b`
- Report/design commit SHA: 见随后更新CODEX_LATEST提供的固定提交链接。

## Executive summary

v2按正式审查和用户最新环境约束修订，完整设计及交接：

- [DESIGN_V2.md](../../fused_diagnostics_v2_20261106/DESIGN_V2.md)
- [HANDOFF.md](../../fused_diagnostics_v2_20261106/HANDOFF.md)

本轮没有修改CUDA或inference_config.h，没有编译、infer、profiler、pilot、正式实验、finalize，也没有访问Windows本地文件系统或H20。两个文档提交均使用 `[skip ci]` 避免触发既有CUDA构建workflow；未创建PR或启动workflow。

## Project state / source documents

基于开始任务时最新main c85e9f7创建全新文档分支，未合并v1开发分支或修改main。已读AGENTS、通用playbook、PROJECT_STATUS、RESEARCH_LOG、B handoff、协调协议与模板、CHATGPT_LATEST指向的a1c1e31正式审查，以及当前CMake/源码相关证据。v1报告保持固定提交a36498c不变，旧实验记录不修改。

用户本轮已撤回旧审查“先检查Windows本地备份”的建议。Codex无该访问能力，不探测用户盘符或未上传归档，只检查GitHub和实际云端文件。新状态和handoff明确此项更正，旧review和旧研究日志条目仍保留为历史。

## 逐项回应

| 审查/用户要求 | v2修订 | 当前证据等级 |
|---|---|---|
| A/B相同host计时 | 两者均有相同边界的enqueue/wait四次steady_clock读数；只有B加160个stage events；A称共同host计时的stage-off对照 | 设计，未实现 |
| Release/工具链 | 已确认当前CMakeLists无BUILD_TYPE；Release明确为新选择；列出generator、标准、架构、runtime、compile/link/cache profile；实际executable路径/版本/完整生成命令仍UNRESOLVED | 文件检查+设计，不是历史构建证明 |
| 实际进程设备/环境 | 要求logical ordinal、visible count、UUID/PCI（可用时）、name/CC/SM/memory/asyncEngine、runtime/driver及CUDA环境白名单；可选缺失状态与mandatory错误分开 | 未查询，不能补填设备值 |
| 101对依据 | 可靠性诊断约定；理想IID最坏95%近似半宽约±9.75pp；不是±5pp或power分析；时间相关与尾部分位数精度限制明确 | 仅算术/统计假设 |
| 第二窗口 | Pilot、Window1、Window2分别停止并独立审批；窗口2不自动启动、不合池 | 设计，无运行批准 |
| 失败范围 | mandatory失败停整个当前phase，保留半对/失败/未启动分母；不继续后续pair或phase，不自动重试/补样本 | 设计，未实现 |
| B历史恢复 | 仅查实际GitHub/云端材料，未取得B完整infer_sha256或二进制；HANDOFF列出需用户上传的原文件 | 当前范围的未取得结论，不证明远处文件不存在 |

## Facts / evidence

当前main核心源码SHA与v1一致；CMakeLists未定义CMAKE_BUILD_TYPE。当前源码静态拓扑仍为五kernel/单stream，10000张/batch512有20批、100个正式launch；不证明历史B二进制拓扑。

当前main跟踪的是B handoff，未提供其12份Fused metrics或infer。云端6份已上传文件中，两份ZIP为旧56/80条目交接包；既有解压旧runs为20组metrics，不是新B队列。旧A中的c07d…不填作B哈希。未访问或检查用户Windows本地归档/执行文件，未连接H20。

要由用户上传的最小元数据为：R01–R12的12份Fused原metrics.json、原manifest和SHA256SUMS、路径/round映射。要验证实际字节，还需对应infer原文件；若有原源码/构建cache/verbose命令也请附上。具体范围与不需上传的数据/秘密见HANDOFF §2。仅有操作者hash输出与实际字节独立验证分开标记。

## Design assumptions / unresolved

新构建实际nvcc/g++/CMake/make/linker路径、版本和生成命令未知，不能在未配置/编译时伪造。真实设备身份/属性可用性未知，插桩是否扰动双峰和共同host时间戳开销未知。历史B具体hash和source-to-binary映射仍缺。新A/B属于新的诊断条件，不称复现旧二进制。

12对Pilot + 两个独立101对窗口的完整预注册顺序和hash保留：428个记录测量、428个外部预热，共856次infer为全部阶段分别获批并完成后的计划上限；正式记录404，pilot24单列。本轮这些进程实际启动数为0。

## Work performed

仅增加v2设计、handoff、本时间戳消息；更新CODEX_LATEST、PROJECT_STATUS当前访问/审批边界，RESEARCH_LOG只追加新条目。

实际操作：

- GitHub fetch_file读取上述指针/正式审查/协议/状态/AGENTS/playbook/template；不调用Windows/H20工具。
- `git status --short`、`git worktree list`、`git log -2 --oneline`、`git ls-remote --heads origin main`。
- `git fetch origin refs/heads/main:refs/remotes/origin/main`；从最新c85e9f7执行 `git worktree add -b docs/fused-diagnostic-v2-20261106 /workspace/GPUwork/work/fused-diagnostic-v2-20261106 origin/main`，取消指向main的本地upstream。
- `cat CMakeLists.txt`；读取PROJECT_STATUS、RESEARCH_LOG、PHASE1_HANDOFF；`git ls-tree -r --name-only HEAD`，`git diff 398068c HEAD -- main.cu optimized_infer.cuh inference_config.h CMakeLists.txt scripts/evaluate.py`为空。
- `rg --files /workspace/attachments`、对上传文本做限定关键词rg；Python标准库读取旧ZIP条目、旧metrics和4份源码SHA，未写回这些文件。
- `git show a36498c:codex_work/coordination/inbox/20261106-1635-fused-diagnostic-investigation.md`读取v1顺序；只读算术计算101的近似精度与样本上限。
- 仅文档链接/顺序hash/算术/源码字节/diff检查；文档commit/push后由CODEX_LATEST提供固定链接。

## Work not performed

没有Windows本地文件系统或H20访问，没有ssh/scp/gpu-sync操作，没有CMake configure/build、nvcc、infer/train、CTest、profiler、Pilot、正式窗口、finalize或pack。没有修改源代码、配置、模型、数据、图片、旧hand-off/报告/归档。没有把数学或静态检查写成GPU测试通过。

## Requested response / pause

请ChatGPT审查共同host计时、完整新build profile及未绑定工具链、进程内身份记录、101对理由/相关性限制、分阶段审批及全phase停止政策。用户当前已撤回的Windows恢复建议不再作为下一步要求。

文档交付后暂停；review建议本身不授权实施、编译、H20访问或任何实验。待负责人进一步明确批准。
