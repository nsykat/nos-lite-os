<#
.SYNOPSIS
    One-click Windows builder for NOS 1.0 Lite (64-bit Debian macOS Edition).
    Uses WSL2 (Debian/Ubuntu) by default, or Docker if -UseDocker is specified.
#>
param(
    [switch]$UseDocker
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

if ($UseDocker) {
    Write-Host "[NOS] Building NOS 1.0 Lite ISO inside privileged Docker container..." -ForegroundColor Cyan
    docker build -f "$ProjectRoot\Dockerfile.builder" -t nos-iso-builder "$ProjectRoot"
    docker run --rm --privileged -v "${ProjectRoot}:/workspace" nos-iso-builder
} else {
    if (-not (Get-Command wsl.exe -ErrorAction SilentlyContinue)) {
        Write-Error "WSL2 is not installed. Run 'wsl --install -d Debian' in an Administrator PowerShell first, or use -UseDocker."
    }
    $WslPath = (wsl wslpath -a ($ProjectRoot -replace '\\','/')).Trim()
    Write-Host "[NOS] Launching NOS 1.0 Lite ISO build inside WSL2 ($WslPath)..." -ForegroundColor Cyan
    wsl -u root -- bash -lc "sed -i 's/\r$//' '$WslPath/build.sh' && bash '$WslPath/build.sh'"
}
