# cc-run.ps1: Windows PowerShell entry point for the cc-bridge Antigravity plugin.
# Finds Git for Windows' bin\bash.exe (not WSL's bash.exe) and passes arguments
# base64-encoded in CC_BRIDGE_ARGV so double quotes and UTF-8 survive intact.
#
# Keep this file ASCII. Windows PowerShell 5.1 reads a BOM-less script in the
# system ANSI code page.

$ErrorActionPreference = 'Stop'

function Find-GitBash {
    if ($env:CC_BRIDGE_BASH) {
        if (Test-Path -LiteralPath $env:CC_BRIDGE_BASH) { return $env:CC_BRIDGE_BASH }
        return $null
    }
    if ($env:AGY_BRIDGE_BASH) {
        if (Test-Path -LiteralPath $env:AGY_BRIDGE_BASH) { return $env:AGY_BRIDGE_BASH }
        return $null
    }
    $roots = @()
    foreach ($git in @(Get-Command git.exe -CommandType Application -All -ErrorAction SilentlyContinue)) {
        $roots += Split-Path (Split-Path $git.Source -Parent) -Parent
    }
    $roots += "$env:ProgramFiles\Git", "$env:LOCALAPPDATA\Programs\Git"
    foreach ($root in $roots) {
        if (-not $root) { continue }
        $bash = Join-Path $root 'bin\bash.exe'
        if (Test-Path -LiteralPath $bash) { return $bash }
    }
    return $null
}

$bash = Find-GitBash
if (-not $bash) {
    [Console]::Error.WriteLine('cc-run: cannot find Git for Windows (bin\bash.exe). Install it, or set CC_BRIDGE_BASH to its bin\bash.exe.')
    exit 127
}

$bytes = New-Object System.Collections.Generic.List[byte]
foreach ($arg in $args) {
    $bytes.AddRange([Text.Encoding]::UTF8.GetBytes([string]$arg))
    $bytes.Add(0)
}
$encoded = [Convert]::ToBase64String($bytes.ToArray())
if ($encoded.Length -gt 32000) {
    [Console]::Error.WriteLine('cc-run: arguments exceed the Windows env limit. Put large context in a file and pass --context-file <path>.')
    exit 64
}
$env:CC_BRIDGE_ARGV = $encoded

[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false

$launcher = (Join-Path $PSScriptRoot 'cc-run').Replace('\', '/')
& $bash $launcher
exit $LASTEXITCODE
