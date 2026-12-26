<#
.SYNOPSIS
    Reinstalls the agent skills listed in skills.json.

.DESCRIPTION
    Runs `npx.cmd skills add` for each package: global scope, symlinked into
    Claude Code and the universal ~/.agents/skills folder, no prompts.
    Safe to run again: existing skills are reinstalled in place.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\install.ps1
#>

$ErrorActionPreference = 'Stop'

# Agents that receive the skills. "universal" is ~/.agents/skills, read by
# Codex, Gemini CLI, GitHub Copilot and other tools that follow the standard.
$Agents = @('universal', 'claude-code')

# The list lives in skills.json, which also builds the site and the guide.
$list = Get-Content -Raw -Encoding UTF8 (Join-Path $PSScriptRoot 'skills.json') | ConvertFrom-Json
$Packages = @($list.skills | Group-Object source | ForEach-Object {
    @{ Source = $_.Name; Skills = @($_.Group | ForEach-Object { $_.name }) }
})

function Test-Requirement {
    param([string]$Command, [string]$Hint)
    if (-not (Get-Command $Command -ErrorAction SilentlyContinue)) {
        Write-Host "Missing requirement: $Command. $Hint" -ForegroundColor Red
        exit 1
    }
}

Test-Requirement 'node'    'Install Node.js 18 or newer from https://nodejs.org'
Test-Requirement 'npx.cmd' 'It ships with Node.js; reinstall Node if it is missing.'
Test-Requirement 'git'     'The skills CLI clones packages with git: https://git-scm.com'

Write-Host "Node $(node --version)" -ForegroundColor DarkGray

$results = @()

foreach ($package in $Packages) {
    $count = $package.Skills.Count
    Write-Host ''
    Write-Host "==> $($package.Source) ($count skill$(if ($count -ne 1) { 's' }))" -ForegroundColor Cyan

    $cliArgs = @('-y', 'skills', 'add', $package.Source, '-g', '-y', '-a') + $Agents + @('--skill') + $package.Skills
    & npx.cmd @cliArgs
    $ok = ($LASTEXITCODE -eq 0)

    $results += [pscustomobject]@{
        Package = $package.Source
        Skills  = $count
        Status  = if ($ok) { 'OK' } else { "FAILED (exit $LASTEXITCODE)" }
    }
}

Write-Host ''
Write-Host '==> Summary' -ForegroundColor Cyan
$results | Format-Table -AutoSize | Out-String | Write-Host

Write-Host '==> Installed global skills' -ForegroundColor Cyan
& npx.cmd -y skills ls -g

$failed = @($results | Where-Object { $_.Status -ne 'OK' })
if ($failed.Count -gt 0) {
    Write-Host "$($failed.Count) package(s) failed. Fix the error above and run the script again." -ForegroundColor Red
    exit 1
}

Write-Host 'All packages installed.' -ForegroundColor Green
