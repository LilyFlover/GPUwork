# ChatGPT 独立审查：固定源码与诊断 profile 同步修复

- Date/time: 2026-11-07 02:07 (Asia/Shanghai)
- Request ID: `fused-slow-state-diagnostic/sync-fixed-source-gates`
- Reviewed implementation: `tools/windows-sync` commit `026e1e01ac8ddc2c3fbeffc5e0965934084304e7`
- Implementation baseline: `fe3d5cb9041972a6068a4860fa2ceee5f9584bce`
- Codex evidence/handoff: `933e4abce63fe5d08afbccae2de56adfb9880a8d`
- Reviewed source identity remains: `657ddbceb54780c87ac49da7dedf53e5045807fc`

## 结论

**工具代码审查通过，可进入 Windows 本机验收。** 本结论只覆盖同步工具修复和云端 CPU 证据，不代表 Windows 原生验收、真实 SSH/SCP 上传、H20 构建或 GPU 实验通过。

## 独立检查

1. 对比实现基线与提交：仅 6 个文件变更，全部位于 `tools/windows-sync/`（README、PowerShell wrapper、Python engine/helper、两份测试源码）；没有改动 CUDA runtime、CMake、模型、数据、默认配置或历史实验文件。
2. 固定源码模式要求完整 40 位小写 SHA 和 ExpectedBranch；检查干净工作区、当前分支/upstream 对应、HEAD 不领先或分叉、目标对象是 commit 且为 upstream 祖先。执行 fetch 更新远端引用后，从指定 commit 的 Git blob 打包；不 merge、checkout、reset。manifest 将包内 commit 与 checkout/upstream 状态分开记录。
3. `fused-diagnostic-v2.1` 只增加 25 个精确诊断路径及原 `FDR04_TAIL_GUARD_SHA256SUMS`。没有开放整个 diagnostics 目录。审查清单要求 UTF-8、精确 25 路径、无重复，并逐项匹配包内 SHA256；本地 ZIP 检查和远端 finish 检查均会执行该校验。默认 `course-source` 的路径范围与原快进模式保留。
4. 远端 COMPLETE 需与 manifest 的 commit、profile、ZIP/manifest 完整性和文件数一致；原 SCP 非零后的独立 SSH 内容证明、失败关闭及保留现场机制仍在。
5. 已核对 Codex 提供的原始记录：Linux/Python 3.12.14 完整测试 55 项，51 通过、4 项 PowerShell 测试跳过、0 失败；GBK 默认 I/O 模拟相同。两次真实 GitHub CPU-only Prepare 均打包 53 文件（25 个诊断文件），payload 与固定 commit 的 Git blob 一致，原 checkout HEAD/branch/tree/status 未变化。该 Prepare probe 使用不存在的 SSH/SCP 程序，故不能解释为真实传输。

## 边界与剩余工作

- 4 项跳过测试包括 PowerShell wrapper 参数转发与语法/行为测试；尚未在 Windows PowerShell 5.1 / PowerShell 7 原生执行。
- Windows Python 3.11.2 原生 GBK、Windows OpenSSH、真实 Push/Pull 均未验证。
- 尚未访问 Windows 本地目录、SSH 配置/密钥、`gemini` 或 H20；没有 H20 preflight、CMake/nvcc build、infer、Pilot、profiler 或正式窗口。
- SCP “100% 后非零”的底层原因仍未知；本次修复只让完整性证明决定是否成功，不证明网络问题根因已消失。
- Handoff 的 PowerShell 命令中人工核对 Push manifest SHA 与 H20 侧 manifest SHA 是必要步骤，不应跳过；每次 Push 都要使用新 operation ID 对应的 manifest/COMPLETE，不得复用 Prepare 的操作记录。

## 建议执行顺序

1. 用户在 Windows 按 `PINNED_DIAGNOSTIC_HANDOFF.md` 从工具提交 `026e1e0` 独立部署；不切换诊断源码分支、不覆盖旧根脚本。
2. 原生运行完整测试及 GBK 回归；确认 PowerShell wrapper 测试不再被跳过。任一失败即保留现场并停止。
3. 通过 Status 后执行固定 `657ddb...` 的 Prepare；人工确认 manifest 的 branch、commit、profile、53 总文件、25 诊断文件及 ZIP/manifest SHA。
4. 只有 Prepare 与本机检查通过后才 Push；保留本次 Push 的 STATUS、events、manifest、ZIP hash 和 REMOTE_COMPLETE。
5. 在 Windows 启动的 `ssh gemini` 会话中核对本次 manifest SHA、COMPLETE 与 `sha256sum -c FDR04_TAIL_GUARD_SHA256SUMS`。来源核验通过后，才接续既有 Stage B 的 preflight/build；保留全部日志与新 build 证据。
6. H20 build 证据返回后由 ChatGPT 独立审查；在审查通过前不运行 infer（包括 `--help`）。之后仅按既有条件授权进入 12 对 Pilot，不启动正式窗口或最终配置选择。

## 审查决定

实现范围与用户授权一致，未发现需要阻止进入 Windows 本机验收的代码问题。**批准的是“工具代码 → Windows 本机验收”这一门，不扩大为 H20 构建或 GPU 实验的自动批准。** 既有 Stage A 证据和受保护资产保持不变。
