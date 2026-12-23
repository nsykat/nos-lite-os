# NOS by SOFTOPARKBD

**NOS** is a precision-engineered 64-bit (`x86_64` / `amd64`) desktop Linux distribution built on **Debian 12 (`Bookworm`)**, combining a **macOS Sonoma-inspired glass desktop** with **2 GB RAM minimum hardware efficiency** (`4 GB+ RAM` recommended), offline & online BIOS/UEFI **Calamares disk installation**, fast **OTA updates**, and a ready-to-work developer and media suite.

- **Official Website:** [nos.nsykat.com](https://nos.nsykat.com/) (English / বাংলা)
- **Organization:** [SOFTOPARKBD](https://nsykat.com/)
- **Official ISO Downloads:** [GitHub Releases (`v1.0`)](https://github.com/nsykat/nos-lite-os/releases/tag/v1.0)
- **Live OTA Update Repo:** `https://nos.nsykat.com/apt/`

## Highlights
- **64-bit Debian 12 Bookworm Base:** Lean `--apt-recommends false` footprint tuned for smooth desktop performance starting at **2 GB RAM** (`zstd` zram, `earlyoom`, and auto-managed swapfile).
- **Smooth Boot & Login:** Mode-aware Plymouth boot splash (`Starting / Restarting / Shutting down NOS`), frosted dark-glass `NOS-Greeter` LightDM theme, and minimal macOS-style login transition overlay.
- **macOS-Inspired Desktop & Smart Compositor:**
  - **Auto GPU / VM Engine:** Runs `Compiz 0.8.18` **Magic Lamp** (macOS Genie S-curve minimize) on hardware GPUs, and automatically switches to ultra-fast `Openbox + Picom v12` (`xrender` macOS Scale-Into-Dock) on software OpenGL VMs (`llvmpipe`).
  - `NOS-Dark` window theme with left circular red/yellow/green traffic-light controls across desktop apps, Chrome, and VS Code.
  - Floating resizable **Plank Dock** (`NOS-Sonoma`), **28px Top Bar** (`Tint2`) with live network speed meter (`↓ / ↑`), **Spotlight** (`Alt + Space` / `Super + Space`), draggable **Desktop Calendar & Weather Widgets**, **Control Center**, **Notification Center**, **Power & Session Dropdown**, **Clipboard History**, **Display & Resolution Settings**, and **System Monitor**.
- **NOS Snip & Edit Studio:** Single-bar dark-glass screenshot & markup studio with crisp Cairo vector icons, per-tool **Color & Size** popovers, **Pen**, **Highlighter**, **Arrow**, **Box**, **Circle**, **Text** (draggable, double-click edit, font color + background/transparent), **Hide/Redact**, **Crop**, **Undo/Redo**, **Save/Copy**, and **Record Screen Video**.
- **Bangla & English Ready:** Built-in **IBus** switcher (`EN` / **Avro Phonetic** / **Probhat** / **InScript**) with `Noto Sans Bengali` & `Lohit Bengali` `fontconfig` fallback.
- **NOS Software Center & Fast OTA Updates:**
  - 1-click Install / Uninstall for **Google Antigravity App**, **Google Antigravity IDE**, **Google Antigravity CLI (`agy`)**, **Kdenlive**, **OBS Studio**, **Nemo**, **Dolphin**, **GIMP**, **Inkscape**, **LibreOffice**, **Telegram**, and **`.tar.gz` / `.tgz` / `.tar.xz` archives**.
  - Slim **`nos-desktop`** OTA package (`~370 KB`) separated from static **`nos-wallpapers`** (`~4 MB`) for fast upgrades with `apt`.
- **Pre-Configured Applications:** Google Chrome (Memory Saver enabled), Visual Studio Code, WPS Office, VLC Media Player, PCManFM (`Delete` to Trash), LXTerminal, Synaptic, and Calamares OS Installer.

## Default Live Session Credentials
When booting from USB / Live ISO (before installing to disk with Calamares):
- **Username:** `nos`
- **Password:** `live`

*(During disk installation via Calamares, you create your own username and password.)*

## Building the Bootable `.iso`
- **Cloud (GitHub Actions):** Run [Build NOS ISO](.github/workflows/build-iso.yml) (`workflow_dispatch`) or push changes outside `website/**` to `main` on `nsykat/nos-lite-os` to build `nos-1.0-amd64.iso`, publish it to Release `v1.0`, and sync its SHA256 into `website/`.
- **Local Windows (WSL2 / Docker):** Run `.\build-windows.ps1` (or `.\build-windows.ps1 -UseDocker`).
- **Quick VM Test (QEMU):** Run `.\test-qemu.ps1`.

## License & Third-Party Notice
- **NOS Scripts, Themes, Configs & Website:** Released under the [MIT License](LICENSE) (`Copyright (c) 2026 SOFTOPARKBD`).
- **Open-Source Base Packages:** Debian GNU/Linux, the Linux kernel, Compiz, Openbox, Picom, Plank, PipeWire, VLC, PCManFM, Calamares, WhiteSur icon/GTK themes, and other included FOSS packages remain licensed under their respective upstream open-source licenses.
- **Third-Party Proprietary Software:** Built `.iso` releases include Google Chrome, Visual Studio Code (binary release), and WPS Office fetched directly from vendor sources during CI build. Google Antigravity App, IDE, and CLI can be installed on demand via **NOS Software Center**. Each remains the property of its respective vendor and is subject to its own EULA / Terms of Service.
- **Trademarks:** All product names, logos, and trademarks are the property of their respective owners. References to "macOS" describe visual/UX inspiration only and do not imply affiliation with or endorsement by Apple Inc.
