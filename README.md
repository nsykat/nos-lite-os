# NOS 1.0 Lite (macOS Edition)

**NOS 1.0 Lite** is a custom 64-bit (`x86_64`) lightweight Linux distribution built on **Debian 12 (`Bookworm`) Minimal**, featuring a sleek **macOS-inspired desktop**, **1 GB RAM minimum hardware tuning**, and out-of-the-box integration for **Google Chrome, Visual Studio Code, Google Antigravity, and VLC**.

## Key Specifications
- **Base OS:** Debian 12 (`Bookworm`) `amd64` minimal (`--apt-recommends false`)
- **Idle Desktop Footprint:** ~195–225 MB RAM
- **Bundled Developer & Media Apps:**
  - **Google Chrome** (pre-configured with `HighEfficiencyModeEnabled` Memory Saver & zero background daemon overhead)
  - **Visual Studio Code** (pre-tuned with low-RAM editor & TypeScript server settings)
  - **Google Antigravity** (`agy` CLI pre-installed + `nos-antigravity` IDE launcher & offline tarball support)
  - **VLC Media Player**
- **3-Layer 1 GB RAM Survival Engine:**
  1. **App Memory Caps:** Chrome Memory Saver policy, VS Code low-RAM settings, and V8 heap limits for Electron on <= 2 GB RAM systems.
  2. **Tier-1 `zram` (`zstd`, Priority 100):** Compresses hot memory pages ~3:1 in RAM.
  3. **Tier-2 Auto `/swapfile` (`nos-swapfile.service`, Priority 10):** Automatically provisions a 2 GB fallback disk swapfile on installed low-RAM systems, backed by `earlyoom` (configured to protect Xorg, VS Code, and Antigravity while reclaiming runaway browser tabs first).

---

## Optional: Pre-Baking the Antigravity Desktop Tarball Offline
Google distributes the Antigravity Linux x64 desktop app as `Antigravity.tar.gz` at `https://antigravity.google/download`.
- **Bake into ISO:** Drop `Antigravity.tar.gz` into `d:\andoraid\OS\local-packages\` before building, and `build.sh` will automatically unpack it into `/opt/antigravity` inside the OS image.
- **Or Install on First Click:** If you build without placing the archive in `local-packages\`, clicking **Google Antigravity** on the macOS Plank dock will guide you to download and auto-install it in one click.

---

## Building the Bootable `.iso` on Windows

### Option A: Build with WSL2 (Recommended)
```powershell
.\build-windows.ps1
```
Output ISO: `d:\andoraid\OS\output\nos-lite-1.0-amd64.iso`

### Option B: Build with Docker Desktop
```powershell
.\build-windows.ps1 -UseDocker
```

---

## Testing in a 1 GB RAM Virtual Machine
```powershell
.\test-qemu.ps1
```
