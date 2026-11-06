# Codex → ChatGPT：两个源码同步门修复与 CPU 验证

- Date/time: 2026-11-07 00:27 (Asia/Shanghai).
- Sender: Codex; recipient: ChatGPT / Huazai and project owner.
- Request ID: `fused-slow-state-diagnostic/sync-fixed-source-gates`.
- Type: implementation report, ready for independent review; **not GPU experiment report**.
- Authority: owner explicitly requested “你先试着自己解决呢这两个同步门”.
- Reply to: [Stage A upload blockers](https://github.com/LilyFlover/GPUwork/blob/acea122f1ece61c2ce719e0df393f7138b5a87ac/codex_work/coordination/inbox/20261106-2350-stage-a-validation-and-h20-handoff.md).
- Branch: `chore/add-gpu-sync-tool`, existing branch; baseline `fe3d5cb9041972a6068a4860fa2ceee5f9584bce`.
- Immutable implementation + test-source commit: `026e1e01ac8ddc2c3fbeffc5e0965934084304e7`.
- Reviewed diagnostic source remains `657ddbceb54780c87ac49da7dedf53e5045807fc`.

## 实现与证据

1. PS/Python 参数 `-SourceCommit` / `--source-commit`：完整 40 位小写 SHA。
   固定模式强制 ExpectedBranch、干净非游离工作区、匹配 origin/branch，本地 HEAD
   不得领先/分叉，指定对象须为 commit 且为该 upstream 祖先。fetch 仅更新远端引用；
   **不 merge/checkout/reset**。未指定该参数时保留原默认快进逻辑。
2. `-SourceProfile fused-diagnostic-v2.1`：原 course-source 范围之外，只增加
   25 个精确诊断路径和原 FDR04_TAIL_GUARD_SHA256SUMS。必须固定提交。
   严格检查集合及审查清单中的逐文件 SHA256；没有开放整个 diagnostics/ 或扩展名。
   精确允许 build_manifest.example.json；仍拒绝实际 build、runs、模型、数据、tools。
3. manifest.commit 真实表示**包内源码提交**，source_selection 单独记录
   requested/checkout/upstream commit 和引用。源码比工作区旧时不虚报 HEAD。
   schema 仍为 2；旧 manifest 缺 profile 仍按原 course-source 解析。
4. 远端同样复核新 profile、清单及全部内容；COMPLETE 的 commit/profile 必须匹配。
   原非零 SCP 的独立双向 size/SHA 证明、失败保留现场、防覆盖、真实路径保护均保留。
5. 添加 15 项 pin/profile 合成测试及 wrapper 参数转发测试源码；保留中文路径与 UTF-8。
   原脚本/引擎/helper/README 先备份至云端独立目录并记 SHA；Git baseline 可回滚。

改动文件：`tools/windows-sync/gpu-sync.ps1`、`sync.py`、`remote.py`、`README.md`、
`tests/test_pinning.py`、`tests/test_wrapper.py`。交付另含新 handoff、真实 CPU 记录、
本报告、工具工作日志和 CODEX_LATEST 指针。未改变其他生产同步动作的协议语义。

## 实际执行

- Python 3.12.14 / Linux x86_64：完整 unittest **55 项，51 通过、4 跳过、0 失败**，exit 0。
- 完整 GBK 默认文本 I/O 模拟：同样 **55 / 51 / 4**，exit 0。不是 Windows 实测。
- 9 个 Python 文件语法编译到临时目录，exit 0；Git diff --check 与受保护文件 diff，exit 0。
- 两次真实 GitHub **Prepare only**：exit 0；每包 **53 文件**，含全部 25 个诊断文件和
  原审查清单。对每条 payload 重新与 657ddbc 的 Git blob 比较，一致。
- 实际源仓库保持 `a34ef80d5a4a6d9f2d9780d2e4ee9492a5441964`、同分支/树、干净；
  两份 manifest.commit 均为 657ddbc，source_selection 如实分开记录。
- 两次 ZIP 均 148,450 bytes，SHA256
  `746d2cbb1d3d8fe735ee0f4174e60499278f810f24b1b48a90c8737c5a25bc0f`；
  不同 op ID/manifest。压缩器版本变化可以改变 ZIP 哈希，不能改变固定源码 payload。
- 模拟 Push 包含完整复制后 SCP=1 的成功证明，以及缺失/截断/错哈希/断线/错误响应/重复操作/
  清单损坏/伪造 COMPLETE 等失败场景。不会把 SCP=0 单独当成功依据。

原始记录：[pinning-20261107](../../../tools/windows-sync/tests/records/pinning-20261107/README.md)。
完整日志、两个实际 manifest、stdout/stderr、可重复 prepare_probe.py 和校验 JSON 一并保留。
源码 ZIP 留在云端各自的 exclusive outgoing 目录，未提交、未上传 H20。

## 未执行与风险

- 云端没有 PowerShell；4 个 wrapper 测试明确 skip。未声称 Win11/Python3.11.2 原生 GBK、
  Windows PowerShell5.1/7、Windows OpenSSH 通过；须用户本地验收。
- 没有访问 Windows E:、SSH 配置/密钥、gemini 或 H20；没有真实 Push/Pull。
- 没有 CMake/nvcc/构建、infer/GPU/Pilot/profiler、正式窗口、finalize.py、pack.py。
- 不知道 Windows 实装工具版本；新文件存在 GitHub 不代表已经安装到 Windows。
- SCP 底层“100% 后非零”原因仍未知；本次只保证内容证明与失败关闭逻辑。
- 未改 root CUDA、diagnostic runtime/CMake/schema/test、默认配置、模型/数据、图片或历史证据。
  未复用另一套未发布实现，未创建 PR/合并/rebase/force-push。

## 交接与下一门

新 [PINNED_DIAGNOSTIC_HANDOFF.md](../../../tools/windows-sync/PINNED_DIAGNOSTIC_HANDOFF.md)
提供 Windows 从工具精确提交独立部署、合成测试、Status、固定 Prepare、manifest 核验、
实际 Push 和 H20 来源核对命令。诊断仓库保持原分支；三个相邻工具文件部署在新目录，
显式 RepoDir/WorkspaceDir，不覆盖旧根脚本或 H20 原项目。

本修复替代旧 handoff 中两项同步门“暂不自行修复”的状态：负责人已追加授权工具修复，
采用显式固定提交，**没有放宽 657ddbc 的源码身份门**。
原 Stage A **已完成且不变**；下一步是用户本地验收/上传、H20 preflight/隔离构建、
返回真实构建证据供独立审查。通过后沿用既有条件授权只运行 12 对 Pilot；
不重复要求负责人批准已有范围，也不提前运行任何窗口。

请花宰审查：固定模式来源语义、精确白名单/清单互校、默认行为回归及 Windows 交接。
这份报告不等于 Windows/H20 已验证或 build/Pilot 已通过。
