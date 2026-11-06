# Stage A 已通过；Windows-local SSH → H20 构建交接

任务：`fused-slow-state-diagnostic/validation-build-h20-pilot`，以 main 更新 `114cc148d4799edfaa850cf6bfd23b232473a2e2` 为准。
验证源码：`657ddbceb54780c87ac49da7dedf53e5045807fc`。

**实际完成的只有云端 Stage A。Stage B/C 均未执行。当前上传门阻塞，先完成下述门0；后续命令是用户在 Windows/H20 执行的交接，不是执行记录。** 不修改诊断 runtime/tests/CMake/schema，不自行修复工具或改变源码身份门。

## 门0：先核对 Windows 同步版本、分支和打包 profile

唯一执行链：Codex → GitHub → 用户 Windows 的 `E:\0_Venus\GPU-H20-Sync\gpu-sync.ps1` → SSH/SCP `gemini` → H20 新暂存目录。Codex 云端没有 Windows 盘符、PowerShell、密钥、SSH配置或 gemini alias。同步工具不运行远端构建/实验。

静态检查了 GitHub 同步分支 `chore/add-gpu-sync-tool` 的 `fe3d5cb9041972a6068a4860fa2ceee5f9584bce`。这不是 Windows 本地版本验证，不能假定用户电脑装的是该版本。已确认的两项门问题：

1. `tools/windows-sync/remote.py:26` 的 SOURCE_PREFIXES 未包含 `diagnostics/`，allowed() 因而排除整个诊断子树。该版本正常 Prepare/Push 也不会打包本次 runtime。Windows 实装版本须由用户核验，不能因为上传成功就推定包含文件。
2. `sync.py:184–192` fetch 后快进到 upstream tip，manifest.commit 是当时 HEAD；没有固定 source-ref 参数。任务要求精确源码 commit `657ddbc`，但观察到诊断分支 tip 为 pointer-only 子提交 `473f162`，之后本轮证据发布还会前进。代码子树相同不等于 manifest.commit 相同。需要花宰/负责人明确固定提交或认可子树哈希映射的方式，不能擅自改 manifest、回退分支或绕过当前跟踪分支门。旧版参考 PS1 也 pull 后打包 tip，不支持任意 source-ref。

**当前不要运行 Prepare/Push 来尝试绕过上述问题；先返回实际 Status/工具版本，取得明确的同步修正/提交处理决定。** 本任务没有修改同步工具，未访问 Windows，也没有上传任何源码。

用户可在现有 Windows PowerShell 中做这些本地检查（无分支切换、无 H20 连接）：

```powershell
$TaskWorkspace = 'E:\0_Venus\GPU-H20-Sync'
$TaskRepo = Join-Path $TaskWorkspace 'GPUwork'
$TaskSync = Join-Path $TaskWorkspace 'gpu-sync.ps1'
Get-Item -LiteralPath $TaskSync
Get-FileHash -Algorithm SHA256 -LiteralPath $TaskSync
# v2 还要求同目录 sync.py、remote.py；如没有，不要冒充 v2。
powershell -NoProfile -File $TaskSync -Action Status -RepoDir $TaskRepo -WorkspaceDir $TaskWorkspace
if ($LASTEXITCODE -ne 0) { throw 'Status failed; stop' }
git -C $TaskRepo branch --show-current
git -C $TaskRepo rev-parse HEAD
git -C $TaskRepo rev-parse --abbrev-ref --symbolic-full-name '@{u}'
git -C $TaskRepo status --short
```

保持 GitHub 与 GPU 的独立身份配置；沿用已经验证的 Windows SSH 设置，不读取/发送私钥，不修改 HOME。分支/commit 不符合任务门时停止，不自动 switch/reset/rebase/merge。正式的 Stage B 指令在这些门修正并复核前不能执行。

## 门通过后：用户本地 Prepare / manifest 复核 / Push

以下仅在批准的工具/profile/提交处理方式落实后使用；此处没有假造不存在的 `-Commit`、`-SourceRef` 或远端执行参数：

```powershell
powershell -NoProfile -File $TaskSync -Action Prepare -RepoDir $TaskRepo -WorkspaceDir $TaskWorkspace
if ($LASTEXITCODE -ne 0) { throw 'Prepare failed; keep evidence' }
# 从实际输出定位本次 outgoing/op-... 的 manifest/ZIP/STATUS，逐项检查。
# 必须包含 reviewed_source.sha256 列出的全部25个 diagnostics 文件及相同 SHA256。
# manifest 的 branch、commit、每文件字节数/hash、ZIP hash 和成功状态都必须符合获批方案。
# 完成上述复核才可继续；Push 自己会再 Prepare，必须复核本次新 manifest，不能沿用旧包判断。
powershell -NoProfile -File $TaskSync -Action Push -RepoDir $TaskRepo -WorkspaceDir $TaskWorkspace
if ($LASTEXITCODE -ne 0) { throw 'Push reported failure; preserve operation and inspect integrity evidence' }
```

v2 暂存路径来自其实际 COMPLETE/操作输出，例如 `/gemini/code/gpu-hw1-sync/incoming/op-.../source/`；不要猜 op ID。ZIP/manifest/COMPLETE 的实际 SHA256、文件集合和解压后内容均须核验。只读模型/数据使用原有实际路径，不能复制 bundle 覆盖 `/gemini/code/gpu-hw1`。

Stage A 证据/本交接不在现有旧 profile 白名单内；如要传这些检查材料，也必须在获批 profile/传输方案中明确列出并核验，不能假定已上传。`reviewed_source.sha256` 是本交付中实际生成/保留的25文件校验清单，不是占位脚本。

## Stage B：用户从 Windows 打开 H20 shell

```powershell
ssh gemini
```

此命令只在用户 Windows 执行。sync.ps1 不执行以下 Bash。H20可能离线，以下步骤不依赖 GitHub/pip/在线下载。先把实际 manifest、reviewed_source.sha256、官方host兼容性资料及本交接按获批方式传到新暂存区。

在 H20 的 Bash 中设置实际值（由本次上传输出/服务器现有安装确定，不能猜路径或自动换工具链）：

```bash
set -eu
: "${SOURCE_ROOT:?set actual verified extracted source directory}"
: "${EXPECTED_SOURCE_SUMS:?set actual uploaded reviewed_source.sha256 path}"
: "${NVCC_PATH:?set approved absolute CUDA 12.6.x nvcc path}"
: "${HOST_CXX_PATH:?set approved absolute supported host compiler path}"
: "${BUILD_ID:?set a new unique build id}"
: "${SOURCE_UPLOAD_REVIEW:?record resolution/reference for the two upload gates}"
SOURCE_ROOT="$(realpath -e "$SOURCE_ROOT")"
case "$SOURCE_ROOT/" in
  /gemini/code/gpu-hw1-sync/incoming/*/) ;;
  *) echo 'STOP: source must be verified isolated incoming staging' >&2; exit 1 ;;
esac
cd "$SOURCE_ROOT"
sha256sum -c "$EXPECTED_SOURCE_SUMS"
DIAG="$SOURCE_ROOT/diagnostics/fused_slow_state_v2_1"
BUILD="$DIAG/build-$BUILD_ID"
EVIDENCE="$SOURCE_ROOT/stage-b-evidence-$BUILD_ID"
case "$BUILD_ID" in ''|*[!A-Za-z0-9_-]*) exit 1 ;; esac
if test -e "$BUILD" || test -L "$BUILD"; then echo 'STOP: build path exists' >&2; exit 1; fi
if test -e "$EVIDENCE" || test -L "$EVIDENCE"; then echo 'STOP: evidence path exists' >&2; exit 1; fi
mkdir "$EVIDENCE"
mkdir "$EVIDENCE/preflight"
runlog() {
  local label="$1"; shift
  printf '%q ' "$@" > "$EVIDENCE/$label.command"
  printf '\n' >> "$EVIDENCE/$label.command"
  set +e
  "$@" > "$EVIDENCE/$label.stdout" 2> "$EVIDENCE/$label.stderr"
  local rc=$?
  set -e
  printf '%s\n' "$rc" > "$EVIDENCE/$label.exit"
  return "$rc"
}
runlog preflight/hostname hostname
runlog preflight/cmake cmake --version
runlog preflight/nvcc "$NVCC_PATH" --version
runlog preflight/host "$HOST_CXX_PATH" --version
runlog preflight/arch "$NVCC_PATH" --list-gpu-arch
runlog preflight/code "$NVCC_PATH" --list-gpu-code
```

每个失败停止，保留原 stdout/stderr/exit。人工/独立审查确认 CMake >=3.22.1、NVIDIA Toolkit 12.6.x、真实 host compiler 官方支持、listing 精确包含 compute_90 与 sm_90；不是看到 driver 显示 CUDA 13.3 就认定 nvcc 合格。不能切换架构/profile/flags、安装另一工具链或自动重试。host支持依据必须是 CUDA12.6 官方兼容性文档的具体版本/条目，加本机真实 host版本，保留离线副本或准确引用和审查记录。

还须提供当前主机实际 H20 身份证据。若服务器现有 nvidia-smi 可用，可额外记录以下查询；不可用/空输出应保存失败，不推断 GPU 不存在，不安装工具绕过：

```bash
runlog preflight/gpu nvidia-smi --query-gpu=name,uuid,pci.bus_id --format=csv,noheader
```

主机查询只是辅助证据，不能代替将来实际 infer 进程中的 ordinal/CC/UUID/PCI/runtime/API-driver 元数据。若当前身份无法确认，停止并返回证据。不能把以往 H20 日志当成本次主机/构建执行证据。

门通过后，使用实际 README 的原配置命令，参数不增加重复 flags：

```bash
if test -e "$BUILD" || test -L "$BUILD"; then echo 'STOP: fresh build required' >&2; exit 1; fi
runlog configure cmake -S "$DIAG" -B "$BUILD" -G 'Unix Makefiles' \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES=90 \
  -DCMAKE_CUDA_COMPILER="$NVCC_PATH" \
  -DCMAKE_CXX_COMPILER="$HOST_CXX_PATH" \
  -DCMAKE_CUDA_HOST_COMPILER="$HOST_CXX_PATH"
runlog build cmake --build "$BUILD" --verbose -j2
```

**不运行 infer_host_timed 或 infer_stage_timed，包括 --help 或额外“正确性预检”。** 若 configure/build 失败，保留整个目录及日志；不得在同一 cache 重试，也不改源代码。返回花宰作窄范围决定。

## 实际 attestation / build manifest / 证据返回

构建成功后，以本次真实输出填写独立的 `toolchain-approved.json`（参考 DIAG/toolchain.example.json，不覆盖模板）：

- status=approved_for_future_build；实际 cmake_version、cuda_version、host_version、host_compiler_id。
- nvcc/host descriptor 为真实 resolved absolute path/字节数/SHA256。
- official_host_support_reviewed 和 review_reference 必须对应真实host兼容性核验；不是模板自动批准。
- preflight_evidence 至少三份真实命令输出 descriptor；保留全部原日志，不能只填 manifest。
- 版本还须与 BUILD/CMakeFiles/<实际CMake版本>/CMakeCUDACompiler.cmake、CMakeCXXCompiler.cmake 一致。不得猜填未知值。

选择实际现有官方测试文件路径和原模型目录，运行已经存在的捕获工具（不执行网络）：

```bash
: "${TOOLCHAIN_JSON:?set actual completed toolchain-approved.json}"
: "${TEST_IMAGES:?set actual official test_images.f32}"
: "${TEST_LABELS:?set actual official test_labels.i32}"
: "${MODEL_DIR:?set actual original model directory}"
: "${OFFICIAL_MANIFEST:?set actual prepare_mnist official manifest}"
: "${SOURCE_REVIEW_REFERENCE:?set actual third static review reference}"
runlog capture python3 "$DIAG/capture_build_manifest.py" \
  --implementation-commit 657ddbceb54780c87ac49da7dedf53e5045807fc \
  --source-review-reference "$SOURCE_REVIEW_REFERENCE" \
  --build-dir "$BUILD" --toolchain-attestation "$TOOLCHAIN_JSON" \
  --images "$TEST_IMAGES" --labels "$TEST_LABELS" --model-dir "$MODEL_DIR" \
  --official-manifest "$OFFICIAL_MANIFEST" --output "$EVIDENCE/build_manifest.json"
sha256sum "$EVIDENCE/build_manifest.json" "$BUILD/infer_host_timed" "$BUILD/infer_stage_timed" > "$EVIDENCE/build_output.sha256"
```

证据收集只复制本次新文件：上传bundle manifest/ZIP hash/COMPLETE/源码25文件hash、preflight/configure/build/capture原日志、toolchain attestation和支持性引用、CMakeCache.txt、compile_commands.json、两份 link.txt、两份生成的Compiler.cmake、architecture-evidence.txt、build manifest、A/B二进制真实大小和SHA256。保留原始H20目录；不要收集全部原项目/build/runs。尽可能附本次两个二进制，便于独立重算hash；若无法附，记录精确路径/大小/hash并明确“云端不可独立读取”。不打包模型或数据集。

以下在 H20 新 EVIDENCE 内收集已完成构建的选定文件，并在负责人确认的实际 sync exports 目录创建唯一 ZIP；它不调用 compiler/infer，不打包整个项目。BUNDLE_MANIFEST/COMPLETE 必须指本次 v2 上传的实际文件；不是本地另一操作的记录。若实际采用不同获批同步版本，先明确对应凭据，不能编造 COMPLETE。

```bash
: "${BUNDLE_MANIFEST:?set actual verified uploaded bundle manifest}"
: "${BUNDLE_COMPLETE:?set actual matching v2 COMPLETE.json}"
: "${HOST_SUPPORT_RECORD:?set actual host compatibility review record file}"
: "${SYNC_EXPORT_DIR:?set designated existing sync exports directory}"
python3 - "$BUILD" "$EVIDENCE" "$TOOLCHAIN_JSON" "$BUNDLE_MANIFEST" "$BUNDLE_COMPLETE" \
  "$HOST_SUPPORT_RECORD" "$EXPECTED_SOURCE_SUMS" "$SYNC_EXPORT_DIR" "$BUILD_ID" <<'PY'
import hashlib, json, pathlib, shutil, sys, zipfile
build, evidence, toolchain, bundle, complete, support, source_sums, exports = map(pathlib.Path, sys.argv[1:9])
build_id = sys.argv[9]
assert evidence.is_dir() and exports.is_dir()
protected = pathlib.Path('/gemini/code/gpu-hw1')
assert not exports.resolve().is_relative_to(protected)
cache = {}
for line in (build / 'CMakeCache.txt').read_text(encoding='utf-8').splitlines():
    if line and not line.startswith(('#', '//')) and '=' in line and ':' in line.split('=', 1)[0]:
        key, value = line.split('=', 1)
        cache[key.split(':', 1)[0]] = value
version = '.'.join(cache['CMAKE_CACHE_' + part + '_VERSION'] for part in ('MAJOR', 'MINOR', 'PATCH'))
generated = evidence / 'generated'
generated.mkdir()  # exclusive; do not overwrite/retry an earlier collection
paths = ['CMakeCache.txt', 'compile_commands.json', 'architecture-evidence.txt',
         'CMakeFiles/' + version + '/CMakeCUDACompiler.cmake',
         'CMakeFiles/' + version + '/CMakeCXXCompiler.cmake',
         'CMakeFiles/infer_host_timed.dir/link.txt', 'CMakeFiles/infer_stage_timed.dir/link.txt',
         'infer_host_timed', 'infer_stage_timed']
for relative in paths:
    source = build / relative
    assert source.is_file() and not source.is_symlink()
    target = generated / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
for source, name in ((toolchain, 'toolchain-attestation.json'), (bundle, 'source-bundle-manifest.json'),
                     (complete, 'source-bundle-COMPLETE.json'), (support, 'host-support-review.txt'),
                     (source_sums, 'reviewed_source.sha256')):
    target = evidence / name
    assert source.is_file() and not source.is_symlink() and not target.exists()
    shutil.copyfile(source, target)
files = sorted(p for p in evidence.rglob('*') if p.is_file())
assert all(not p.is_symlink() for p in evidence.rglob('*'))
assert sum(p.stat().st_size for p in files) <= 300 * 1024 * 1024
def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for part in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(part)
    return h.hexdigest()
lines = [digest(p) + '  ' + p.relative_to(evidence).as_posix() for p in files]
output = exports / ('build-evidence-' + build_id + '.zip')
with zipfile.ZipFile(output, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
    for path in files:
        archive.write(path, path.relative_to(evidence).as_posix())
    archive.writestr('SHA256SUMS', '\n'.join(lines) + '\n')
assert output.stat().st_size <= 100 * 1024 * 1024
with pathlib.Path(str(output) + '.sha256').open('x', encoding='ascii') as stream:
    stream.write(digest(output) + '  ' + output.name + '\n')
print(output)
print('SHA256:', digest(output))
PY
```

若任何文件缺失/超限/复制失败，停止并保留这次新目录和部分输出，不在原目录重试或清理。大型文件确实不能传回时，应在新审批的采集方式中附其精确路径/大小/hash并明确“不可独立读取”，而不是删除必需项后冒充完整 ZIP。此证据压缩是本任务允许的范围，不是课程最终提交包；本交接中的 H20 命令尚未执行验证。

用户在 Windows 下载（实际 ZIP 路径来自上一步，不是占位文件）：

```powershell
$RemoteEvidenceZip = Read-Host '输入本次 H20 exports 中实际证据 ZIP 的绝对路径'
powershell -NoProfile -File $TaskSync -Action Pull -RemoteFile $RemoteEvidenceZip -RepoDir $TaskRepo -WorkspaceDir $TaskWorkspace
if ($LASTEXITCODE -ne 0) { throw 'Pull failed; preserve operation evidence' }
# 核对 incoming/archives 的完成状态、大小和SHA256，再把实际ZIP/清单附到对话或独立GitHub证据分支。
```

## 强制停点

Stage B 返回后，花宰独立审查实际证据。通过后会签发绑定真实 build-manifest hash、run ID、相同环境、H20/CC9.0、UUID+PCI require_available、固定0.10描述阈值、Pilot schedule hash 的 approval 和精确命令；届时既有用户条件授权已足够，不重复索取许可。

**本交接没有真实 build manifest，也没有可执行的 Pilot approval/命令。不要用 synthetic_schema_fixtures 的 manifest/approval 代替。** Stage C目前启动进程数为0。不自行运行额外infer、Window1/2、101对、finalize/pack或最终提交打包，不更改v0/512和历史资产。
