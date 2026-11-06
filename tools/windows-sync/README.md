# Windows ↔ H20 同步工具 v2

本目录只负责源码交接和实验结果归档，不训练、不运行 CNN、不覆盖 H20 原项目。开发分支为 `chore/add-gpu-sync-tool`；工具不会切换 Git 分支、reset 或合并 main。

## 依赖与默认目录

- Windows PowerShell 5.1 或 PowerShell 7；Windows 的两种版本仍需本地验收。
- **新增 Windows 依赖：Python 3.10+，仅标准库，无需 pip 安装。** 默认依次查找 `py -3`、`python3`、`python`，也可传 `-PythonExe`。
- Git、OpenSSH Client；H20 已有的 Python 3.10+、SSH/SCP 服务。
- 保持 `gpu-sync.ps1`、`sync.py`、`remote.py` 三个文件相邻，不能只复制一个 PS1。

从仓库中的 `tools/windows-sync/gpu-sync.ps1` 启动时，默认 RepoDir 是仓库根目录，WorkspaceDir 是仓库的父目录。例如 Windows 仓库为 `E:\0_Venus\GPU-H20-Sync\GPUwork` 时，默认工作区就是 `E:\0_Venus\GPU-H20-Sync`，不会创建 `tools/windows-sync/GPUwork` 嵌套克隆。

可显式指定 `-RepoDir`、`-WorkspaceDir`。工作区必须在仓库外；输出目录中的符号链接/目录联接重定向会被拒绝。已有的旧版 outgoing/incoming/archives 不会被删除或覆盖。v2 生成的文件改为按唯一操作目录组织，不能再依赖旧版 ZIP 文件名模式查找新包。

```text
<WorkspaceDir>/
  outgoing/op-<UTC>-<UUID>/       Prepare / Push 的源码包、manifest、事件和状态
  incoming/op-<UTC>-<UUID>/       Pull 的临时/完整结果与状态
  operations/op-<UTC>-<UUID>/     手动 Archive 的事件与状态
  archives/op-<UTC>-<UUID>/       已校验归档及 ARCHIVE_MANIFEST.json
```

每次操作采用独占创建，即使时间相同也不会覆盖旧结果。`STATUS.json.state=complete` 才表示本次操作成功；`failed`、`interrupted` 和遗留 `running` 均不可视为成功。进程被强制结束、断电等不可捕获的中断可能留下 running。失败文件保留，不自动清理，也不自动恢复/合并旧操作；重跑创建新的 ID。

## 五个 Action

| Action | 行为 |
|---|---|
| Prepare | 检查干净仓库及 upstream；默认 fetch 后仅允许快进，指定 SourceCommit 时只更新远端引用、不移动 HEAD；读取选定 commit 的 Git blob 打包；不连接 H20 |
| Push | Prepare 后向独立远端操作目录上传 ZIP/manifest，独立验证并安全解压；不覆盖原项目 |
| Pull | 读取远端 ZIP 元数据，下载至临时文件，两端验证后保存与归档；不执行 ZIP 内代码 |
| Archive | 检查本地 ZIP 全部内容、复制并复核归档；保留输入文件 |
| Status | 仅检查本地 Git 与本工具操作状态，不 fetch、不连接 GPU、不创建工作区；upstream 信息明确标为可能过期 |

`-ExpectedBranch` 可限制 Prepare/Push 的当前分支。即使本地分支领先 upstream，脚本也会拒绝，不会替你 push。v2 manifest 是 JSON，旧 `.manifest.txt` 仍原样保留，但不作为 v2 完整性证明。

### 固定已审查源码与诊断 profile

新增 `-SourceCommit <完整40位小写Git SHA>` / `--source-commit`，以及
`-SourceProfile course-source|fused-diagnostic-v2.1` / `--source-profile`。
默认 `course-source` 保留原打包范围；省略 SourceCommit 时保留原 fetch/快进语义。

固定提交模式必须同时指定 `-ExpectedBranch`。本地分支与 `origin/<ExpectedBranch>`
须对应、工作区须干净，本地 HEAD 不得领先/分叉，指定提交须已存在且为该 upstream
的祖先 commit。短 SHA、树对象、不相关历史、错误分支或未取得的对象会拒绝。
**只 fetch 远端引用，不 merge、checkout、reset，也不因 upstream 前进而改变包内源码。**
浅克隆未取得历史提交时停止，不自动扩大取源范围；由操作者明确处理 Git 历史。

`fused-diagnostic-v2.1` 必须显式固定提交：在原源码范围之外，只添加
`remote.DIAGNOSTIC_FILES` 中的 25 条精确路径及
`codex_work/fused_diagnostics_runtime_20261106/FDR04_TAIL_GUARD_SHA256SUMS`。
不开放整个 diagnostics 目录；原目录中的构建、运行结果、新增未审查文件仍排除。
`build_manifest.example.json` 是唯一精确允许的该名称示例，不能据此上传 build 目录。
任一必需文件缺失、原审查清单格式/集合/逐文件哈希不符，均在 SSH 前失败。
远端也复核该清单，COMPLETE 必须返回相同 commit/profile。

manifest 的 `commit` 始终指**包内源码提交**；`source_selection` 另记
`mode`、`requested_commit`、`checkout_commit`、`upstream_commit`、`upstream_ref`。
例如工作区 HEAD=a34ef80、包内源码=657ddbc 是可追溯的两个事实，不把工作区 HEAD
冒充已审查源码。旧 schema-2 manifest 缺省 profile 按 course-source 解释。

示例（只打包，访问 GitHub，不连接 H20）：

```powershell
# 工具目录与被打包仓库可分离；已验证的三个工具文件须始终相邻。
# 下列路径是由用户在 Windows 上设置的参数，云端不会读取它们。
$RepoDir = 'E:\0_Venus\GPU-H20-Sync\GPUwork'
$WorkspaceDir = 'E:\0_Venus\GPU-H20-Sync'
& .\tools\windows-sync\gpu-sync.ps1 -Action Prepare `
  -RepoDir $RepoDir -WorkspaceDir $WorkspaceDir `
  -ExpectedBranch codex/fused-diagnostic-runtime-20261106 `
  -SourceCommit 657ddbceb54780c87ac49da7dedf53e5045807fc `
  -SourceProfile fused-diagnostic-v2.1
```

先用 Status 核对**被打包仓库**的当前分支/跟踪关系；错误分支不得自动切换。
升级工具时不要把诊断源码仓库切到工具分支；从工具提交独立部署三个相邻文件，
再显式传 RepoDir/WorkspaceDir。不要覆盖已有 Windows 根目录脚本或 H20 项目。
新参数仅扩展源码交接，未授权云端 SSH/H20 或任何新实验。

## 传输判定与异常

SCP 的退出码始终记录，但不是完整性的唯一依据：

1. 上传后通过**新的 SSH 请求**读取远端文件大小及 SHA256；ZIP 和 manifest 分别检查。
2. 下载前后都读取远端大小及 SHA256，与本地临时文件比较。源文件变化则失败。
3. SCP 非零或超时，但独立验证完整时，操作可继续，并记录 `verified_nonzero_scp` 告警。
4. SCP 为 0，但文件缺失、截断、内容错误时，仍必须失败。
5. 独立验证 SSH 非零、断线、响应缺失或 request ID 错误时，绝不推测成功。

SSH 请求使用 schema 和独立 request ID，忽略非协议 banner，要求唯一匹配响应。连接超时 15 秒；每个原生进程默认最长 300 秒，可通过 `-TimeoutSeconds` 调整。Ctrl+C/可捕获的终止信号会停止本工具创建的子进程组，保留操作记录。事件日志只保存退出码、耗时、超时标记及诊断类别，**不保存原始原生 stdout/stderr、完整命令行、私钥路径或环境变量**。因此日志可证明失败阶段，但不等同于完整的 OpenSSH 协议诊断。

原来的“传到 100% 但退出码 1”的底层原因仍未复现。本次修复的是成功判定与证据保留，不声称解决了跳板或服务端会话关闭问题。

## H20 原项目保护与 ZIP 安全

默认远端暂存根目录仍为 `/gemini/code/gpu-hw1-sync/incoming`，每次新增 `op-.../`：

```text
op-.../
  RECEIVING.json
  source.zip.partial
  manifest.json.partial
  FINISH.lock                 开始最终验证后独占创建
  source.partial/             解压/复核中；失败时可留下
  source/                     内容核验完成后的源码
  source.zip
  manifest.json
  COMPLETE.json               最后创建的远端完成凭据
```

在远端解析真实路径后，拒绝写入 `/gemini/code/gpu-hw1` 及其子目录；这个固定保护不会因覆盖 `-RemoteProjectDir` 而失效。配置的项目路径也同样受保护。尾斜杠、`.`、重复斜杠和指向原项目的符号链接不能绕过比较。远端父目录解析为稳定真实路径，后续请求固定该操作根目录。

远端 helper 通过 SSH stdin 临时执行，不安装文件到原项目。路径作为 JSON 数据传递，不插入远端 shell 命令。仅向新操作目录写入，不删除原数据，不调用清理/reset。

解压前检查：路径穿越、绝对路径、反斜杠、Windows 保留名/别名、重复及大小写冲突、父路径文件冲突、链接/特殊文件、加密条目、条目数量、大小上限、所有 payload 的 CRC 和 SHA256。源码 ZIP 必须与 manifest 文件集合完全一致。解压后重新核验集合、大小和 SHA256，再写 COMPLETE。当前限制：ZIP ≤100 MiB、展开 ≤300 MiB、条目 ≤10000；大于限制会拒绝，保留原输入，不尝试自动拆分。

## 源码范围与可复现性

`git ls-tree -z` 枚举固定提交，`git cat-file blob` 读取不可变内容；不读取工作区源码。因此 `core.autocrlf`、smudge filter 和打包期间工作区变化不会改变已固定提交的内容。路径排序、ZIP 时间戳和权限固定；不同 Python/zlib 版本不承诺 ZIP 压缩字节完全一致，逐文件 SHA256 是内容复现依据。

manifest schema 2 记录：仓库、branch、完整源码 commit、source_profile、source_selection、operation ID、ZIP 精确字节数/哈希、每条相对路径/大小/SHA256。manifest 自身的精确大小和哈希另外保存于传输事件及远端 COMPLETE，避免循环自哈希。

- 保留原源码范围：根目录必需文件及 scripts/tests/v0 等指定前缀。
- **显式排除 tools/**，Windows 工具、测试和原脚本备份不会进入 GPU 源码包。
- `HANDOFF_FILES.tsv` 是 Phase A `CODE_REVIEW.md` 引用的交接清单，已添加**唯一精确路径**允许项；没有扩大 `.tsv` 扩展名白名单。Phase A 审查文档存在而清单缺失时拒绝打包。
- 必需的 CMake、main.cu 和两个网络头文件缺失时拒绝打包；选中的 Git symlink/submodule 会被拒绝。
- 模型、数据、build、runs、私钥及凭据文件不打包。`data/manifest.json` 仅在被 Git 跟踪时保留该单个元数据文件。
- `codex_work/phase1_dense_argmax/` 不在此源码 profile 中，不能用本包冒充已同步独立候选。将来需要时应单独审查明确的 profile。
- 诊断 profile 的附加范围以上述精确清单为准；不会因此扩大默认 profile 或 `.tsv` 等全局扩展名范围。

本工具生成的是**源码交接包**，不是课程最终提交 ZIP；后者继续使用原项目的提交流程。

## HOME 与两套 SSH 身份

不修改 HOME、USERPROFILE 或调用者的环境。保留已有 Git 的 `GIT_SSH_COMMAND`；`-GitSshCommand` 只设置 Git 子进程的环境，不传给 GPU SSH/SCP。GPU 使用 `gemini` alias 或显式 `-SshConfig`、`-GpuIdentityFile`；配置路径含空格也作为独立参数传递。指定 GPU identity 时才追加 `IdentitiesOnly=yes`。

若 HOME 被其它软件改写，应使用正确的显式配置选择，而不是在脚本中永久覆盖 HOME。例如先确认已有 `.ssh/config` 分别为 GitHub 和 gemini 指定正确身份，然后将其传给 `-SshConfig`；Git 可沿用已验证的 `GIT_SSH_COMMAND`。不上传或粘贴私钥。

默认不强制开启 SHA-1 `ssh-rsa`。如旧跳板确实需要，可明确传 `-AllowLegacyRsa`，或仅在相关 SSH Host 配置中设置；不因此改动 GitHub 的身份或算法。主机密钥验证保持启用，不自动接受未知主机密钥。

## Windows 本地验收：只用模拟，不连接 H20

先在 Windows 获取此功能分支。若已有未提交修改，先保留它们，不执行 reset：

```powershell
git switch chore/add-gpu-sync-tool
git pull --ff-only
py -3 --version
git --version
Get-Command powershell, pwsh -ErrorAction SilentlyContinue

# 运行全部测试；Git 使用临时本地 fixture，SSH/SCP 都是 Python 模拟子进程。
py -3 -B -m unittest discover -s tools/windows-sync/tests -v
# 或使用 PowerShell 测试入口：
powershell -NoProfile -File tools/windows-sync/tests/run-tests.ps1
pwsh -NoProfile -File tools/windows-sync/tests/run-tests.ps1
```

测试会自动检测两种 PowerShell；已安装的版本均执行 wrapper 测试。未安装版本不能视为已验证。Linux 真实路径/符号链接测试在 Windows 上明确 skip；其 Linux 实测记录见 VALIDATION.md。

测试覆盖 SCP 0/1/255 完整、缺失、截断、同长度错误哈希、断线、超时后完整、manifest 单独损坏、独立 SSH 校验失败、错误响应 ID、远端完成后断线、下载期间源变化、重复和并发操作、CRC 损坏、归档及状态、CRLF 与中文路径等。全部使用合成 fixture，不是新 GPU 性能结果。

新增测试覆盖历史提交固定、工作区落后时不快进、重复包内容一致、无效/树/非祖先对象、
错误分支/upstream、脏/游离/领先/分叉仓库、25 文件及清单完整性、默认范围隔离、
新 profile 的模拟非零 SCP 成功和伪造 COMPLETE profile 拒绝。
`tests/run_gbk_tests.py` 模拟默认 GBK 文本 I/O；不等同 Windows 原生验收。

再执行只读 Status；即使指定不存在的 GPU 配置，此操作也不会调用 SSH：

```powershell
powershell -NoProfile -File tools/windows-sync/gpu-sync.ps1 -Action Status
pwsh -NoProfile -File tools/windows-sync/gpu-sync.ps1 -Action Status
```

可选的本地真实仓库打包验收（仅访问 GitHub，不连接 GPU；要求工作区干净、upstream 正确）：

```powershell
powershell -NoProfile -File tools/windows-sync/gpu-sync.ps1 -Action Prepare `
  -ExpectedBranch chore/add-gpu-sync-tool
```

检查返回的 operation ID 对应 outgoing 目录：`STATUS.json` 为 complete，manifest 中包含 HANDOFF_FILES.tsv，不包含任何 `tools/`、数据或模型。当前阶段不要运行真实 Push/Pull；H20 联调另行安排。

## 后续生产命令接口（本轮不执行）

五个旧 Action/参数继续支持。示意：

```powershell
# 未来获得 H20 联调许可后再运行；Push 仅上传至独立操作目录。
# .\tools\windows-sync\gpu-sync.ps1 -Action Push
# .\tools\windows-sync\gpu-sync.ps1 -Action Pull -RemoteFile /path/to/results.zip
# .\tools\windows-sync\gpu-sync.ps1 -Action Archive -InputZip .\results.zip
```

原版完整保存在 `reference/gpu-sync.8ae09e6.ps1`，SHA256 为 `9a20d99d8d87972a3d33939a0e70be2d65add2d06d488bdef5d8e026d9c88c99`。该文件仅作回滚参考，不在测试中执行，也不会传至 GPU。
