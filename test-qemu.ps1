<#
.SYNOPSIS
    Boots output\nos-lite-1.0-amd64.iso in QEMU strictly capped at 1024 MB (1 GB) RAM
    to verify NOS Lite performance and responsiveness under minimum hardware limits.
#>
$IsoPath = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "output\nos-lite-1.0-amd64.iso"

if (-not (Test-Path $IsoPath)) {
    Write-Error "ISO not found at $IsoPath. Run .\build-windows.ps1 first!"
}

if (-not (Get-Command qemu-system-x86_64 -ErrorAction SilentlyContinue)) {
    Write-Host "QEMU not found in PATH. Install via: winget install SoftwareFreedomConservancy.QEMU" -ForegroundColor Yellow
    exit 1
}

Write-Host "[NOS] Booting NOS 1.0 Lite with strict 1024 MB RAM limit..." -ForegroundColor Green
qemu-system-x86_64 `
    -m 1024M `
    -smp 2 `
    -cdrom $IsoPath `
    -boot d `
    -vga virtio `
    -display sdl,gl=off `
    -usb -device usb-tablet
