# 固定 657ddbc 的 Windows → H20 源码交接

本轮负责人要求“先自己解决两个同步门”；修复在原工具分支
`chore/add-gpu-sync-tool`，工具实现提交为
`026e1e01ac8ddc2c3fbeffc5e0965934084304e7`。
诊断源码仍为 `657ddbceb54780c87ac49da7dedf53e5045807fc`，没有修改 runtime。

云端已验证：55 项测试中 51 项通过、4 项 PowerShell 测试因未安装而跳过；
完整 GBK 默认文本 I/O 模拟同样通过。两次真实 GitHub Prepare 各 53 个文件，
全部等于固定提交的 Git blob，含 25 个诊断文件和原审查清单；工作区 HEAD 未移动。
这不是 Windows/真实 SSH/H20 联调通过。下面由用户在 Windows/H20 执行。

## 1. Windows 独立部署工具，不切换诊断仓库分支

沿用已验证的 GitHub 身份配置；不修改 HOME，不读取或上传密钥。
以下只访问 GitHub/本地文件，不连接 H20，也不覆盖已有根目录 gpu-sync.ps1。
如当前仓库不是诊断分支，停止并报告；本流程不会自动换分支。

```powershell
$TaskWorkspace = 'E:\0_Venus\GPU-H20-Sync'
$TaskRepo = Join-Path $TaskWorkspace 'GPUwork'
$ToolCommit = '026e1e01ac8ddc2c3fbeffc5e0965934084304e7'
$SourceCommit = '657ddbceb54780c87ac49da7dedf53e5045807fc'
$SourceBranch = 'codex/fused-diagnostic-runtime-20261106'

$ActualBranch = git -C $TaskRepo branch --show-current
if ($LASTEXITCODE -ne 0 -or ($ActualBranch -join '').Trim() -ne $SourceBranch) {
    throw 'STOP: diagnostic branch mismatch; do not auto-switch'
}
$Upstream = git -C $TaskRepo rev-parse --abbrev-ref --symbolic-full-name '@{u}'
if ($LASTEXITCODE -ne 0 -or ($Upstream -join '').Trim() -ne ('origin/' + $SourceBranch)) {
    throw 'STOP: unexpected upstream'
}
$Dirty = git -C $TaskRepo status --porcelain --untracked-files=all
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'STOP: preserve dirty repository' }

# 只获取工具分支引用；不 checkout、不 merge，不改工作区。
git -C $TaskRepo fetch origin refs/heads/chore/add-gpu-sync-tool:refs/remotes/origin/chore/add-gpu-sync-tool
if ($LASTEXITCODE -ne 0) { throw 'Tool fetch failed' }
git -C $TaskRepo merge-base --is-ancestor $ToolCommit refs/remotes/origin/chore/add-gpu-sync-tool
if ($LASTEXITCODE -ne 0) { throw 'Tool commit not available on expected branch' }

$Deploy = Join-Path $TaskWorkspace ('tool-pinned-' + [guid]::NewGuid().ToString('N'))
if (Test-Path -LiteralPath $Deploy) { throw 'Never overwrite an existing deployment' }
New-Item -ItemType Directory -Path $Deploy -ErrorAction Stop | Out-Null
$ToolZip = Join-Path $Deploy 'tool.zip'
git -C $TaskRepo archive --format=zip "--output=$ToolZip" $ToolCommit tools/windows-sync
if ($LASTEXITCODE -ne 0) { throw 'Tool archive failed; retain deployment directory' }
Expand-Archive -LiteralPath $ToolZip -DestinationPath (Join-Path $Deploy 'payload') -ErrorAction Stop
$ToolDir = Join-Path $Deploy 'payload\tools\windows-sync'
$TaskSync = Join-Path $ToolDir 'gpu-sync.ps1'
Get-FileHash -Algorithm SHA256 -LiteralPath $TaskSync

# 本地合成测试，无真实 SSH/SCP；检查实际输出，不能把 skip 当通过。
py -3 -B -m unittest discover -s (Join-Path $ToolDir 'tests') -v
if ($LASTEXITCODE -ne 0) { throw 'Windows tests failed; stop before Prepare/Push' }
py -3 -B (Join-Path $ToolDir 'tests\run_gbk_tests.py')
if ($LASTEXITCODE -ne 0) { throw 'GBK regression failed; stop' }
# 如装有 Windows PowerShell 5.1 和 pwsh，测试自动逐一运行 wrapper。

$CommonArgs = @(
    '-RepoDir', $TaskRepo, '-WorkspaceDir', $TaskWorkspace,
    '-ExpectedBranch', $SourceBranch, '-SourceCommit', $SourceCommit,
    '-SourceProfile', 'fused-diagnostic-v2.1'
)
& powershell.exe -NoProfile -File $TaskSync -Action Status @CommonArgs
if ($LASTEXITCODE -ne 0) { throw 'Status failed' }
$Prepared = & powershell.exe -NoProfile -File $TaskSync -Action Prepare @CommonArgs
if ($LASTEXITCODE -ne 0) { throw 'Prepare failed; keep operation evidence' }
$Prepared -join [Environment]::NewLine
$Status = ($Prepared -join [Environment]::NewLine) | ConvertFrom-Json
if ($Status.state -ne 'complete') { throw 'Prepare incomplete' }
$Op = Join-Path (Join-Path $TaskWorkspace 'outgoing') $Status.operation_id
$ManifestPath = Join-Path $Op 'manifest.json'
$Manifest = [IO.File]::ReadAllText($ManifestPath, [Text.Encoding]::UTF8) | ConvertFrom-Json
if ($Manifest.commit -ne $SourceCommit -or $Manifest.branch -ne $SourceBranch -or
    $Manifest.source_profile -ne 'fused-diagnostic-v2.1' -or
    $Manifest.source_selection.mode -ne 'pinned_commit' -or
    $Manifest.source_selection.requested_commit -ne $SourceCommit) { throw 'Source identity mismatch' }
$DiagFiles = @($Manifest.files | Where-Object { $_.path.StartsWith('diagnostics/') })
if ($DiagFiles.Count -ne 25 -or @($Manifest.files).Count -ne 53) { throw 'Source file set mismatch' }
$Zip = Join-Path $Op 'source.zip'
if ((Get-Item -LiteralPath $Zip).Length -ne $Manifest.zip.size -or
    (Get-FileHash -Algorithm SHA256 -LiteralPath $Zip).Hash.ToLowerInvariant() -ne $Manifest.zip.sha256) {
    throw 'Local ZIP integrity failure'
}
$Manifest.source_selection | Format-List
Get-FileHash -Algorithm SHA256 -LiteralPath $ManifestPath
```

工具自动验证精确 25 文件集合及审查清单 SHA256；上述人工复核补充来源与配置核对。
HEAD 可为已审查源码的后续文档提交，例如 a34ef80；**manifest.commit 必须仍为 657ddbc**，
checkout/upstream 的真实 SHA 单独记录。工作区领先/分叉或 Git 缺历史对象时会停止。
不允许手改 manifest、回退/强推分支或省略 profile 来绕过失败。

## 2. 用户在 Windows 执行 Push，仍不运行实验

通过上面的本地测试与 Prepare/manifest 检查后，使用同一 PowerShell 会话中的变量：

```powershell
$Pushed = & powershell.exe -NoProfile -File $TaskSync -Action Push @CommonArgs
if ($LASTEXITCODE -ne 0) { throw 'Push failed; keep local/remote evidence, no automatic retry' }
$Pushed -join [Environment]::NewLine
$PushStatus = ($Pushed -join [Environment]::NewLine) | ConvertFrom-Json
if ($PushStatus.state -ne 'complete') { throw 'Push incomplete' }
$PushOp = Join-Path (Join-Path $TaskWorkspace 'outgoing') $PushStatus.operation_id
$PushManifestPath = Join-Path $PushOp 'manifest.json'
$PushManifest = [IO.File]::ReadAllText($PushManifestPath, [Text.Encoding]::UTF8) | ConvertFrom-Json
$Complete = [IO.File]::ReadAllText((Join-Path $PushOp 'REMOTE_COMPLETE.json'), [Text.Encoding]::UTF8) | ConvertFrom-Json
if ($PushManifest.commit -ne $SourceCommit -or $Complete.commit -ne $SourceCommit -or
    $Complete.source_profile -ne 'fused-diagnostic-v2.1' -or $Complete.file_count -ne 53) {
    throw 'Pushed source identity mismatch'
}
Get-FileHash -Algorithm SHA256 -LiteralPath $PushManifestPath
$RemoteSource = '/gemini/code/gpu-hw1-sync/incoming/' + $PushStatus.result.remote_stage_suffix
$RemoteSource
ssh gemini
```

Push 会创建新操作并重新固定同一提交；须保留**本次 Push** 的 manifest、STATUS、事件及
REMOTE_COMPLETE，不能引用先前 Prepare 的操作 ID。SCP 非零但独立 SSH 内容证明完整时，
complete 可以带 warnings；独立证明失败或内容不符仍必须停止。不要据本次修复声称跳板会话问题已消失。

## 3. 用户在 H20 核对本次来源，再接续原 Stage B

仅在 Windows 打开的 H20 shell 执行；云端未执行这些命令。
把 SOURCE_ROOT 设置为上一步实际打印的 RemoteSource，不猜操作 ID。

```bash
: "${SOURCE_ROOT:?set actual verified Push source path}"
SOURCE_ROOT="$(realpath -e "$SOURCE_ROOT")"
case "$SOURCE_ROOT/" in
  /gemini/code/gpu-hw1-sync/incoming/op-*/source/) ;;
  *) echo 'STOP: source must be new isolated staging' >&2; exit 1 ;;
esac
BUNDLE_MANIFEST="$SOURCE_ROOT/../manifest.json"
BUNDLE_COMPLETE="$SOURCE_ROOT/../COMPLETE.json"
EXPECTED_SOURCE_SUMS="$SOURCE_ROOT/codex_work/fused_diagnostics_runtime_20261106/FDR04_TAIL_GUARD_SHA256SUMS"
sha256sum "$BUNDLE_MANIFEST" "$BUNDLE_COMPLETE"
# manifest SHA 必须与 Windows 本次 Push 打印值一致。
cd "$SOURCE_ROOT"
sha256sum -c "$EXPECTED_SOURCE_SUMS"
```

审查清单已随固定源码包包含，逐字节来自 657ddbc，不需要临时重生成或另行上传。
新包不包含 Stage A 证据目录或 Windows 工具；这不影响源码构建，Stage A 证据在 GitHub。

接续原 [WINDOWS_H20_HANDOFF.md 的 Stage B 及证据返回命令](https://github.com/LilyFlover/GPUwork/blob/acea122f1ece61c2ce719e0df393f7138b5a87ac/codex_work/stage_a_validation_20261106_657ddbc/WINDOWS_H20_HANDOFF.md#stage-b用户从-windows-打开-h20-shell)。
本文件只替代旧文档的“两项同步门阻塞”及旧 Prepare/Push 示例；不覆盖历史文档，
不放宽工具链、sm_90、全新 build、模型/数据只读、证据返回和独立构建审查要求。
SOURCE_UPLOAD_REVIEW 应记本工具实现 SHA、实际操作 ID 和来源核验记录。
不要运行 infer（包括 --help），直到实际 build 证据通过独立审查；届时按既有授权只进行
12 对 Pilot，不能提前开始正式窗口、finalize.py 或 pack.py。

Stage B/C 仍未执行；没有新的准确率、耗时或二进制证据。Windows 测试/真实上传若失败，
保留现场返回具体输出，不在原项目上修补或自动重试。
