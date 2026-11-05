[CmdletBinding()]
param(
    [ValidateSet("Prepare", "Push", "Pull", "Archive", "Status")]
    [string]$Action = "Prepare",
    [string]$RepoUrl = "git@github.com:LilyFlover/GPUwork.git",
    [string]$WorkspaceDir = "",
    [string]$RepoDir = "",
    [string]$SshTarget = "gemini",
    [string]$RemoteProjectDir = "/gemini/code/gpu-hw1",
    [string]$RemoteStagingDir = "/gemini/code/gpu-hw1-sync/incoming",
    [string]$RemoteFile = "",
    [string]$InputZip = ""
)

$ErrorActionPreference = "Stop"

# Keep all local sync data beside this script unless the caller overrides it.
if ([string]::IsNullOrWhiteSpace($WorkspaceDir)) { $WorkspaceDir = $PSScriptRoot }
if ([string]::IsNullOrWhiteSpace($RepoDir)) { $RepoDir = Join-Path $WorkspaceDir "GPUwork" }
$OutgoingDir = Join-Path $WorkspaceDir "outgoing"
$IncomingDir = Join-Path $WorkspaceDir "incoming"
$ArchiveDir = Join-Path $WorkspaceDir "archives"

function Require-Command([string]$Name) {
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Required command '$Name' was not found. Install/enable it and reopen PowerShell."
    }
}

function GitOut([string[]]$GitArgs) {
    $result = & git @GitArgs
    $code = $LASTEXITCODE
    if ($code -ne 0) { throw "Git command failed (exit $code): git $($GitArgs -join ' ')" }
    return (($result | ForEach-Object { [string]$_ }) -join "`n").Trim()
}

function Ensure-Repo {
    Require-Command "git"
    New-Item -ItemType Directory -Force -Path $WorkspaceDir | Out-Null

    if (-not (Test-Path -LiteralPath $RepoDir)) {
        Write-Host "Cloning $RepoUrl into $RepoDir ..."
        & git clone $RepoUrl $RepoDir
        if ($LASTEXITCODE -ne 0) { throw "git clone failed (exit $LASTEXITCODE)." }
    }
    elseif (-not (Test-Path -LiteralPath (Join-Path $RepoDir ".git"))) {
        throw "RepoDir exists but is not a Git repository: $RepoDir. No files were changed."
    }

    $remote = GitOut @("-C", $RepoDir, "remote", "get-url", "origin")
    if ($remote -notmatch '^(https://github\.com/LilyFlover/GPUwork(?:\.git)?|git@github\.com:LilyFlover/GPUwork\.git)$') {
        throw "Unexpected Git origin: $remote. Expected LilyFlover/GPUwork; no files were changed."
    }

    $dirty = GitOut @("-C", $RepoDir, "status", "--porcelain", "--untracked-files=all")
    if (-not [string]::IsNullOrWhiteSpace($dirty)) {
        Write-Host $dirty -ForegroundColor Yellow
        throw "Local repository has modified/untracked files. Commit or stash them first; this script will not discard them."
    }

    $branch = GitOut @("-C", $RepoDir, "branch", "--show-current")
    if ([string]::IsNullOrWhiteSpace($branch)) {
        throw "Repository is in detached-HEAD state. Check out the branch Codex pushes to, then retry."
    }
    $upstream = GitOut @("-C", $RepoDir, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    if (-not $upstream.StartsWith("origin/", [StringComparison]::OrdinalIgnoreCase)) {
        throw "Current branch upstream is '$upstream', not origin. Refusing to pull an unexpected branch."
    }

    Write-Host "Fetching latest origin/$branch ..."
    & git -C $RepoDir fetch --prune origin
    if ($LASTEXITCODE -ne 0) { throw "git fetch failed (exit $LASTEXITCODE)." }
    & git -C $RepoDir pull --ff-only
    if ($LASTEXITCODE -ne 0) { throw "git pull --ff-only failed. Check branch tracking/divergence. No reset was attempted." }

    $commit = GitOut @("-C", $RepoDir, "rev-parse", "HEAD")
    $upstreamCommit = GitOut @("-C", $RepoDir, "rev-parse", "@{u}")
    if ($commit -ne $upstreamCommit) {
        throw "Local HEAD ($commit) does not equal upstream ($upstreamCommit). Push local commits or check branch state; refusing to package a commit that is not the GitHub branch tip."
    }
    $short = GitOut @("-C", $RepoDir, "rev-parse", "--short=8", "HEAD")
    $branch = GitOut @("-C", $RepoDir, "branch", "--show-current")
    return @{ Commit = $commit; Short = $short; Branch = $branch }
}

function Is-Allowed([string]$Path) {
    $p = $Path.Replace("\", "/")
    $name = [IO.Path]::GetFileName($p)
    $ext = [IO.Path]::GetExtension($p).ToLowerInvariant()

    # Explicitly exclude generated/runtime data and common binary payloads.
    if ($p -match '(^|/)(build[^/]*|runs|model)(/|$)') { return $false }
    if ($p -match '(^|/)(\.git|__pycache__|\.ipynb_checkpoints|\.venv|venv)(/|$)') { return $false }
    if ($p -match '\.(f32|i32|bin|pt|pth|onnx|zip|gz|exe|dll|so|o|a|cubin|fatbin|pdf)$') { return $false }
    if ($p -match '(?i)(secret|credential|token|password|\.env)') { return $false }
    if ($ext -in @(".pem", ".key", ".pub", ".p12", ".pfx")) { return $false }

    $rootFiles = @(
        "CMakeLists.txt", "COURSE_REQUIREMENTS.md", "FINAL_VALIDATION.md",
        "README.md", "REPORT.md", "inference_config.h", "main.cu",
        "optimized_infer.cuh", "requirements.txt", "evaluation.json", ".gitignore"
    )
    if ($rootFiles -contains $p) { return $true }
    if ($p -eq "data/manifest.json") { return $true }

    # baselines/ is included because reference implementations/metadata may be needed
    # to compare Codex changes. Binary/model/data exclusions above still apply.
    $prefixes = @(
        "scripts/", "tests/", "v0/", "baselines/",
        "snapshots/pre_optimization/", "codex_work/phase_a_review/"
    )
    $extensions = @(".py", ".cu", ".cuh", ".h", ".hpp", ".cpp", ".cc", ".cmake", ".txt", ".md", ".json", ".yml", ".yaml", ".sh", ".ps1", ".bat", ".sum")
    foreach ($prefix in $prefixes) {
        if ($p.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) {
            return ($extensions -contains $ext -or $name -eq "SHA256SUMS")
        }
    }
    return $false
}

function New-SourceBundle($Info) {
    Add-Type -AssemblyName System.IO.Compression
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    New-Item -ItemType Directory -Force -Path $OutgoingDir | Out-Null

    $trackedText = GitOut @("-C", $RepoDir, "ls-files")
    $selected = @($trackedText -split "`n" |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) -and (Is-Allowed $_) } |
        Sort-Object -Unique)
    if ($selected.Count -eq 0) { throw "No eligible tracked source files found. Check the repository branch and allowlist." }

    $stamp = Get-Date -Format "yyyyMMdd-HHmmss-fff"
    $zipPath = Join-Path $OutgoingDir "gpu-hw1-source-$($Info.Short)-$stamp.zip"
    $included = New-Object System.Collections.Generic.List[string]
    $zip = [System.IO.Compression.ZipFile]::Open($zipPath, [System.IO.Compression.ZipArchiveMode]::Create)
    try {
        foreach ($rel in $selected) {
            $relativeNative = $rel.Replace("/", [IO.Path]::DirectorySeparatorChar)
            $full = Join-Path $RepoDir $relativeNative
            if (-not (Test-Path -LiteralPath $full -PathType Leaf)) {
                throw "Tracked file is missing from the working tree: $rel. Bundle creation stopped."
            }
            $fileInfo = Get-Item -LiteralPath $full -Force
            if (([int]$fileInfo.Attributes -band [int][IO.FileAttributes]::ReparsePoint) -ne 0) {
                throw "Refusing to package a reparse point/symlink: $rel"
            }
            $entry = $zip.CreateEntry($rel.Replace("\", "/"), [System.IO.Compression.CompressionLevel]::Optimal)
            $src = [IO.File]::OpenRead($full)
            $dst = $entry.Open()
            try { $src.CopyTo($dst) } finally { $dst.Dispose(); $src.Dispose() }
            $included.Add($rel)
        }
    }
    catch {
        if ($zip) { $zip.Dispose(); $zip = $null }
        if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }
        throw
    }
    finally {
        if ($zip) { $zip.Dispose() }
    }

    $hash = (Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash
    $size = (Get-Item -LiteralPath $zipPath).Length
    $sizeMiB = [Math]::Round($size / 1MB, 2)
    $manifestPath = "$zipPath.manifest.txt"
    $manifest = @(
        "GPU-H20 source handoff bundle",
        "Created: $(Get-Date -Format o)",
        "Repository: $RepoUrl",
        "Branch: $($Info.Branch)",
        "Commit: $($Info.Commit)",
        "File count: $($included.Count)",
        "ZIP size MiB: $sizeMiB",
        "SHA256: $hash",
        "",
        "Included paths:"
    ) + @($included.ToArray())
    Set-Content -LiteralPath $manifestPath -Value $manifest -Encoding UTF8

    Write-Host ""
    Write-Host "SOURCE BUNDLE READY" -ForegroundColor Green
    Write-Host "ZIP:      $zipPath"
    Write-Host "Size:     $sizeMiB MiB"
    Write-Host "SHA256:   $hash"
    Write-Host "Manifest: $manifestPath"
    Write-Host "Files:    $($included.Count)"
    if ($size -ge 30MB) { Write-Warning "Bundle is at/above 30 MiB; inspect the manifest before uploading." }

    return @{
        ZipPath = $zipPath
        ManifestPath = $manifestPath
        Hash = $hash
        SizeBytes = $size
        SizeMiB = $sizeMiB
        FileCount = $included.Count
        BaseName = [IO.Path]::GetFileNameWithoutExtension($zipPath)
    }
}

function Validate-RemotePath([string]$Path, [string]$Label) {
    if ($Path -notmatch '^/[A-Za-z0-9._/-]+$' -or $Path -match '(^|/)\.\.(?:/|$)') {
        throw "$Label must be a simple absolute Linux path containing only letters, digits, dot, underscore, slash, or hyphen: $Path"
    }
}

function Invoke-Ssh([string]$RemoteCommand) {
    $output = & ssh -o BatchMode=yes -o "PubkeyAcceptedAlgorithms=+ssh-rsa" -o ServerAliveInterval=30 -o ServerAliveCountMax=3 $SshTarget $RemoteCommand
    $code = $LASTEXITCODE
    if ($code -ne 0) { throw "SSH command failed (exit $code) using target '$SshTarget'. Test: ssh -o PubkeyAcceptedAlgorithms=+ssh-rsa $SshTarget hostname" }
    return (($output | ForEach-Object { [string]$_ }) -join "`n").Trim()
}

function Invoke-Scp([string]$Source, [string]$Destination) {
    & scp -o BatchMode=yes -o "PubkeyAcceptedAlgorithms=+ssh-rsa" -o ServerAliveInterval=30 -o ServerAliveCountMax=3 $Source $Destination
    $code = $LASTEXITCODE
    if ($code -ne 0) { throw "SCP failed (exit $code). Check SSH alias '$SshTarget', key authentication, and remote path." }
}

function Push-Source {
    Require-Command "ssh"
    Require-Command "scp"
    Validate-RemotePath $RemoteProjectDir "RemoteProjectDir"
    Validate-RemotePath $RemoteStagingDir "RemoteStagingDir"
    if ($RemoteStagingDir.Equals($RemoteProjectDir, [StringComparison]::Ordinal) -or
        $RemoteStagingDir.StartsWith($RemoteProjectDir.TrimEnd('/') + "/", [StringComparison]::Ordinal)) {
        throw "RemoteStagingDir must be outside the active project directory. This protects the live H20 project."
    }

    $info = Ensure-Repo
    Write-Host "Using branch $($info.Branch), commit $($info.Commit)"
    $bundle = New-SourceBundle $info

    $zipName = [IO.Path]::GetFileName($bundle.ZipPath)
    $remoteZip = "$($RemoteStagingDir.TrimEnd('/'))/$zipName"
    $remoteManifest = "$remoteZip.manifest.txt"
    $remoteStage = "$($RemoteStagingDir.TrimEnd('/'))/$($bundle.BaseName)"

    Write-Host "Checking H20 target '$SshTarget' and creating isolated staging directory ..."
    $setupCommand = "set -eu; test -d '$RemoteProjectDir'; mkdir -p '$RemoteStagingDir'; test ! -e '$remoteZip'; test ! -e '$remoteStage'"
    [void](Invoke-Ssh $setupCommand)

    Write-Host "Uploading source ZIP and manifest ..."
    Invoke-Scp $bundle.ZipPath "${SshTarget}:$remoteZip"
    Invoke-Scp $bundle.ManifestPath "${SshTarget}:$remoteManifest"

    $remoteHashOutput = Invoke-Ssh "sha256sum '$remoteZip'"
    $hashMatch = [regex]::Match($remoteHashOutput, '(?m)^([0-9a-fA-F]{64})\s')
    if (-not $hashMatch.Success) { throw "Could not read remote SHA256 output: $remoteHashOutput" }
    $remoteHash = $hashMatch.Groups[1].Value.ToUpperInvariant()
    if ($remoteHash -ne $bundle.Hash.ToUpperInvariant()) {
        throw "SHA256 mismatch! Local=$($bundle.Hash), remote=$remoteHash. The archive has NOT been extracted."
    }
    Write-Host "Remote SHA256 verified: $remoteHash" -ForegroundColor Green

    Write-Host "Extracting into isolated staging (active project will not be modified) ..."
    $extractCommand = "set -eu; command -v python3 >/dev/null 2>&1; test ! -e '$remoteStage'; mkdir '$remoteStage'; python3 -m zipfile -e '$remoteZip' '$remoteStage'; find '$remoteStage' -type f | wc -l"
    $countOutput = Invoke-Ssh $extractCommand
    $countMatches = [regex]::Matches($countOutput, '(?m)^\s*(\d+)\s*$')
    if ($countMatches.Count -eq 0) { throw "Could not verify extracted file count. Staging remains at $remoteStage" }
    $remoteCount = [int]$countMatches[$countMatches.Count - 1].Groups[1].Value
    if ($remoteCount -ne $bundle.FileCount) {
        throw "Extracted file count mismatch: local manifest=$($bundle.FileCount), remote=$remoteCount. Staging remains at $remoteStage"
    }

    Write-Host ""
    Write-Host "PUSH COMPLETE" -ForegroundColor Green
    Write-Host "Commit:  $($info.Commit)"
    Write-Host "Stage:   $remoteStage"
    Write-Host "Files:   $remoteCount (count verified)"
    Write-Host "SHA256:  $remoteHash"
    Write-Host "The active project was NOT overwritten. Review the staged files before copying selected changes into it."
}

function Archive-Results([string]$ZipToArchive) {
    if ([string]::IsNullOrWhiteSpace($ZipToArchive)) { throw "Provide a ZIP path." }
    if (-not (Test-Path -LiteralPath $ZipToArchive -PathType Leaf)) { throw "ZIP not found: $ZipToArchive" }
    Add-Type -AssemblyName System.IO.Compression
    Add-Type -AssemblyName System.IO.Compression.FileSystem

    $stamp = Get-Date -Format "yyyyMMdd-HHmmss-fff"
    $destDir = Join-Path $ArchiveDir $stamp
    New-Item -ItemType Directory -Force -Path $destDir | Out-Null
    $dest = Join-Path $destDir ([IO.Path]::GetFileName($ZipToArchive))
    Copy-Item -LiteralPath $ZipToArchive -Destination $dest
    $hash = (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash
    $size = [Math]::Round((Get-Item -LiteralPath $dest).Length / 1MB, 2)

    $zip = [System.IO.Compression.ZipFile]::OpenRead($dest)
    try {
        $entries = @($zip.Entries | ForEach-Object { "{0}`t{1} bytes" -f $_.FullName, $_.Length })
    }
    finally { $zip.Dispose() }

    $manifest = @(
        "GPU-H20 experiment archive",
        "Archived: $(Get-Date -Format o)",
        "Original: $((Resolve-Path -LiteralPath $ZipToArchive).Path)",
        "Archive: $dest",
        "Size MiB: $size",
        "SHA256: $hash",
        "",
        "ZIP entries:"
    ) + $entries
    Set-Content -LiteralPath (Join-Path $destDir "ARCHIVE_MANIFEST.txt") -Value $manifest -Encoding UTF8

    Write-Host "Archived: $dest" -ForegroundColor Green
    Write-Host "Size:     $size MiB"
    Write-Host "SHA256:   $hash"
    return $dest
}

function Pull-Results {
    Require-Command "ssh"
    Require-Command "scp"
    if ([string]::IsNullOrWhiteSpace($RemoteFile)) { throw "Use -Action Pull -RemoteFile '/absolute/path/to/results.zip'" }
    Validate-RemotePath $RemoteFile "RemoteFile"
    if (-not $RemoteFile.EndsWith(".zip", [StringComparison]::OrdinalIgnoreCase)) {
        throw "RemoteFile must point to a .zip archive."
    }

    New-Item -ItemType Directory -Force -Path $IncomingDir | Out-Null
    $leaf = [IO.Path]::GetFileName($RemoteFile)
    $localPath = Join-Path $IncomingDir $leaf
    if (Test-Path -LiteralPath $localPath) {
        $stem = [IO.Path]::GetFileNameWithoutExtension($leaf)
        $localPath = Join-Path $IncomingDir "$stem-$(Get-Date -Format 'yyyyMMdd-HHmmss-fff').zip"
    }

    Write-Host "Downloading $RemoteFile from '$SshTarget' ..."
    Invoke-Scp "${SshTarget}:$RemoteFile" $localPath
    Write-Host "Downloaded: $localPath" -ForegroundColor Green
    [void](Archive-Results $localPath)
    Write-Host "The downloaded original is retained in incoming; the timestamped archive is stored in archives."
}

function Show-Status {
    if (-not (Test-Path -LiteralPath (Join-Path $RepoDir ".git"))) {
        Write-Host "Repository not cloned yet: $RepoDir"
        return
    }
    Write-Host "Workspace: $WorkspaceDir"
    Write-Host "Origin:   $(GitOut @('-C', $RepoDir, 'remote', 'get-url', 'origin'))"
    Write-Host "Branch:   $(GitOut @('-C', $RepoDir, 'branch', '--show-current'))"
    Write-Host "Commit:   $(GitOut @('-C', $RepoDir, 'rev-parse', 'HEAD'))"
    & git -C $RepoDir status --short
    if ($LASTEXITCODE -ne 0) { throw "git status failed." }
}

try {
    switch ($Action) {
        "Prepare" {
            $info = Ensure-Repo
            Write-Host "Updated branch $($info.Branch) to $($info.Commit)"
            [void](New-SourceBundle $info)
        }
        "Push" { Push-Source }
        "Pull" { Pull-Results }
        "Archive" {
            if ([string]::IsNullOrWhiteSpace($InputZip)) { throw "Use -Action Archive -InputZip <downloaded-results.zip>" }
            [void](Archive-Results $InputZip)
        }
        "Status" { Show-Status }
    }
}
catch {
    Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
