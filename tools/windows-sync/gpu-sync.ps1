[CmdletBinding()]
param(
    [ValidateSet('Prepare', 'Push', 'Pull', 'Archive', 'Status')]
    [string]$Action = 'Prepare',
    [string]$RepoUrl = 'git@github.com:LilyFlover/GPUwork.git',
    [string]$WorkspaceDir = '',
    [string]$RepoDir = '',
    [string]$SshTarget = 'gemini',
    [string]$RemoteProjectDir = '/gemini/code/gpu-hw1',
    [string]$RemoteStagingDir = '/gemini/code/gpu-hw1-sync/incoming',
    [string]$RemoteFile = '',
    [string]$InputZip = '',
    [string]$PythonExe = '',
    [string]$SshExe = 'ssh',
    [string]$ScpExe = 'scp',
    [string]$SshConfig = '',
    [string]$GpuIdentityFile = '',
    [string]$GitSshCommand = '',
    [string]$ExpectedBranch = '',
    [string]$SourceCommit = '',
    [ValidateSet('course-source', 'fused-diagnostic-v2.1')]
    [string]$SourceProfile = 'course-source',
    [ValidateRange(1, 86400)][int]$TimeoutSeconds = 300,
    [switch]$AllowLegacyRsa
)

# Never change HOME, USERPROFILE or the caller's SSH environment.
$ErrorActionPreference = 'Stop'
try {
    $engine = Join-Path $PSScriptRoot 'sync.py'
    if (-not (Test-Path -LiteralPath $engine -PathType Leaf)) {
        throw 'Keep the complete tools/windows-sync directory together.'
    }
    $pythonPrefix = @()
    if ([string]::IsNullOrWhiteSpace($PythonExe)) {
        if (Get-Command py -ErrorAction SilentlyContinue) {
            $PythonExe = 'py'
            $pythonPrefix = @('-3')
        }
        elseif (Get-Command python3 -ErrorAction SilentlyContinue) { $PythonExe = 'python3' }
        elseif (Get-Command python -ErrorAction SilentlyContinue) { $PythonExe = 'python' }
        else { throw 'Python 3.10+ is required. Install it or pass -PythonExe.' }
    }
    $engineArgs = @(
        '-B', $engine, $Action,
        '--repo-url', $RepoUrl, '--ssh-target', $SshTarget,
        '--remote-project', $RemoteProjectDir, '--remote-staging', $RemoteStagingDir,
        '--ssh-exe', $SshExe, '--scp-exe', $ScpExe,
        '--timeout', [string]$TimeoutSeconds, '--source-profile', $SourceProfile
    )
    foreach ($pair in @(
        @('--workspace', $WorkspaceDir), @('--repo', $RepoDir),
        @('--remote-file', $RemoteFile), @('--input-zip', $InputZip),
        @('--ssh-config', $SshConfig), @('--gpu-identity', $GpuIdentityFile),
        @('--git-ssh-command', $GitSshCommand), @('--expected-branch', $ExpectedBranch),
        @('--source-commit', $SourceCommit)
    )) {
        if (-not [string]::IsNullOrWhiteSpace($pair[1])) { $engineArgs += $pair }
    }
    if ($AllowLegacyRsa) { $engineArgs += '--allow-legacy-rsa' }
    # Scoped to this script, not the caller/global preference. The Python engine
    # owns native exit-code handling, including verified SCP nonzero transfers.
    $PSNativeCommandUseErrorActionPreference = $false
    & $PythonExe @pythonPrefix @engineArgs
    $engineExit = $LASTEXITCODE
    if ($null -eq $engineExit) { throw 'Python did not return an exit status.' }
    exit $engineExit
}
catch {
    Write-Error 'GPU sync launcher failed. Check Python 3.10+, executable paths and the complete tool directory.' -ErrorAction Continue
    exit 1
}
