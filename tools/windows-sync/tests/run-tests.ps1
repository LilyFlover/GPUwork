[CmdletBinding()]
param([string]$PythonExe = '')
$ErrorActionPreference = 'Stop'
try {
    $prefix = @()
    if ([string]::IsNullOrWhiteSpace($PythonExe)) {
        if (Get-Command py -ErrorAction SilentlyContinue) {
            $PythonExe = 'py'
            $prefix = @('-3')
        }
        elseif (Get-Command python3 -ErrorAction SilentlyContinue) { $PythonExe = 'python3' }
        else { $PythonExe = 'python' }
    }
    $PSNativeCommandUseErrorActionPreference = $false
    & $PythonExe @prefix -B -m unittest discover -s $PSScriptRoot -v
    exit $LASTEXITCODE
}
catch {
    Write-Error 'Test launcher failed. Check Python 3.10+ and Git.' -ErrorAction Continue
    exit 1
}
