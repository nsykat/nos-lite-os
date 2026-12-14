# NOS 1.0 by SOFTOPARKBD

**NOS 1.0** is a precision-engineered 64-bit (`x86_64` / `amd64`) desktop Linux distribution built on **Debian 12 (`Bookworm`)**, combining a **macOS Sonoma-inspired glass desktop** with **1 GB RAM minimum hardware efficiency**, offline & online BIOS/UEFI **Calamares disk installation**, and a ready-to-work developer and media suite.

- **Organization:** [SOFTOPARKBD](https://nsykat.com)
- **Official ISO Downloads:** [GitHub Releases (`v1.0`)](https://github.com/nsykat/nos-lite-os/releases/tag/v1.0)
- **Landing Page:** Open [`website/index.html`](website/index.html) (English / বাংলা)

## Highlights
- **64-bit Debian 12 Bookworm Base:** Lean `--apt-recommends false` footprint tuned for smooth desktop performance starting at **1 GB RAM** (`zstd` zram, `earlyoom`, and auto-managed 2 GB swapfile).
- **macOS-Inspired Desktop & Animations:**
  - `Compiz 0.8.18` **Magic Lamp** (macOS Genie S-curve minimize default) plus selectable **Zoom**, **Curved Fold**, **Sidekick**, **Glide 2**, and **Openbox + Picom** low-RAM modes.
  - `NOS-Dark` window theme with left circular red/yellow/green traffic-light controls across desktop apps, Chrome, and VS Code.
  - Floating resizable **Plank Dock** (`NOS-Sonoma`), **28px Top Bar** (`Tint2`) with live network speed meter (`↑ / ↓`), **Spotlight** (`Alt + Space` / `Super + Space`), draggable **Desktop Calendar & Weather Widgets**, **Control Center**, **System Monitor** (CPU, GPU, RAM, Disk, Network), and **Capture Studio** (Screenshot & Screen Recorder).
- **Pre-Configured Applications:** Google Chrome (Memory Saver enabled), Visual Studio Code, Google Antigravity (`agy` CLI + launcher), WPS Office, VLC Media Player, PCManFM (`Delete` to Trash), LXTerminal, Synaptic, and Calamares OS Installer.

## Default Live Session Credentials
When booting from USB / Live ISO (before installing to disk with Calamares):
- **Username:** `nos`
- **Password:** `live`

*(During disk installation via Calamares, you create your own username and password.)*

## Building the Bootable `.iso`
- **Cloud (GitHub Actions):** Push changes outside `website/**` to `main` on `nsykat/nos-lite-os` to automatically build `nos-1.0-amd64.iso`, publish it to Release `v1.0`, and sync its SHA256 into `website/`.
- **Local Windows (WSL2 / Docker):** Run `.\build-windows.ps1` (or `.\build-windows.ps1 -UseDocker`).
- **Quick 1 GB RAM VM Test (QEMU):** Run `.\test-qemu.ps1`.

## License & Third-Party Notice
- **NOS Scripts, Themes, Configs & Website:** Released under the [MIT License](LICENSE) (`Copyright (c) 2026 SOFTOPARKBD`).
- **Open-Source Base Packages:** Debian GNU/Linux, the Linux kernel, Compiz, Openbox, Picom, Plank, PipeWire, VLC, PCManFM, Calamares, WhiteSur icon/GTK themes, and other included FOSS packages remain licensed under their respective upstream open-source licenses.
- **Third-Party Proprietary Software:** Built `.iso` releases include Google Chrome, Visual Studio Code (binary release), Google Antigravity, and WPS Office fetched directly from vendor sources during CI build. Each remains the property of its respective vendor and is subject to its own EULA / Terms of Service.
- **Trademarks:** All product names, logos, and trademarks are the property of their respective owners. References to "macOS" describe visual/UX inspiration only and do not imply affiliation with or endorsement by Apple Inc.
