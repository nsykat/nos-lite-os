<div align="center">

<img src="website/assets/logo.jpeg" alt="NOS Logo" width="96" style="border-radius: 22px;" />

# NOS

### **macOS Elegance. Debian Speed. 2 GB RAM Ready.**

A precision-engineered 64-bit (`x86_64` / `amd64`) desktop Linux operating system built on **Debian 12 (`Bookworm`)** by **[SOFTOPARKBD](https://nsykat.com/)** — combining a frosted dark-glass desktop, smart GPU/VM compositing, fast signed OTA updates, and a complete everyday productivity & developer suite.

[![Base: Debian 12 Bookworm](https://img.shields.io/badge/Base-Debian%2012%20Bookworm-A81D33?style=for-the-badge&logo=debian&logoColor=white)](https://www.debian.org/)
[![Arch: amd64 (64-bit)](https://img.shields.io/badge/Arch-amd64%20(64--bit)-0EA5E9?style=for-the-badge&logo=linux&logoColor=white)](https://github.com/nsykat/nos-lite-os/releases/tag/v1.0)
[![RAM: 2 GB Minimum](https://img.shields.io/badge/RAM-2%20GB%20Minimum-10B981?style=for-the-badge)](https://nos.nsykat.com/#architecture)
[![OTA: Live APT Repo](https://img.shields.io/badge/OTA-nos.nsykat.com%2Fapt-2563EB?style=for-the-badge)](https://nos.nsykat.com/apt/)
[![License: MIT](https://img.shields.io/badge/License-MIT-64748B?style=for-the-badge)](LICENSE)

[**⬇ Download Bootable ISO (`v1.0`)**](https://github.com/nsykat/nos-lite-os/releases/tag/v1.0) &nbsp;•&nbsp; [**🌐 Official Website**](https://nos.nsykat.com/) &nbsp;•&nbsp; [**📖 User Guide**](https://nos.nsykat.com/#guide) &nbsp;•&nbsp; [**💬 Community**](https://nos.nsykat.com/#community) &nbsp;•&nbsp; [**🏢 SOFTOPARKBD**](https://nsykat.com/)

<br />

<img src="website/assets/og-preview.jpg" alt="NOS Desktop Operating System Preview" width="100%" />

</div>

---

## ✨ What Makes NOS Different

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🪟 Signature Frosted-Glass Desktop</h3>
      <p>Clean <strong>28px top menu bar</strong> with live download/upload network speed meter (<code>↓ / ↑</code>), magnifying <strong>NOS-Sonoma Plank dock</strong>, circular left traffic-light controls (<code>NOS-Dark</code>), draggable <strong>Weather &amp; Calendar widgets</strong>, and instant <strong>Spotlight</strong> search.</p>
    </td>
    <td width="50%" valign="top">
      <h3>⚡ Smart Auto GPU / VM Compositor</h3>
      <p>Automatically runs hardware-accelerated <strong>Compiz 0.8.18 Magic Lamp</strong> (macOS Genie minimize) on Intel/AMD/NVIDIA GPUs, and switches to ultra-fast <strong>Openbox + Picom v12 (XRender)</strong> on software-rendered VMs (<code>llvmpipe</code>) for ~1.5s instant login.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🎛️ 100% Live Dynamic Control Center</h3>
      <p>macOS-inspired frosted Bento Control Center with real-time <strong>Wi-Fi scanner &amp; inline password connector</strong>, <strong>Bluetooth scanner &amp; pairing</strong>, <strong>Focus (DND)</strong>, <strong>Widgets toggle</strong>, hardware/XRandR <strong>Brightness</strong>, <strong>PipeWire Sound + Mute</strong>, and live <strong>Dock resizing</strong>.</p>
    </td>
    <td width="50%" valign="top">
      <h3>✂️ NOS Snip &amp; Edit Studio + Recorder</h3>
      <p>Single-bar dark-glass annotation studio with crisp Cairo vector icons, per-tool <strong>Color &amp; Size</strong> popovers, <strong>Pen</strong>, <strong>Highlighter</strong>, <strong>Arrow</strong>, <strong>Shapes</strong>, draggable/editable <strong>Text labels</strong> (custom font &amp; transparent/colored background), <strong>Redact</strong>, <strong>Crop</strong>, and <strong>Screen Video Recorder</strong>.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🛍️ NOS Software Center &amp; Slim OTA</h3>
      <p>1-click Install / Uninstall for <strong>Google Antigravity App</strong>, <strong>Antigravity IDE</strong>, <strong>Antigravity CLI (<code>agy</code>)</strong>, <strong>Kdenlive</strong>, <strong>OBS Studio</strong>, <strong>Nemo</strong>, <strong>Dolphin</strong>, <strong>GIMP</strong>, <strong>LibreOffice</strong>, and local <code>.tar.gz</code> / <code>.deb</code> archives — backed by ~370 KB signed OTA updates.</p>
    </td>
    <td width="50%" valign="top">
      <h3>🌐 Native English &amp; বাংলা Experience</h3>
      <p>Top-bar keyboard switcher supporting <strong>English (US)</strong>, <strong>Avro Phonetic</strong>, <strong>Bangla Probhat</strong>, and <strong>Bangla InScript</strong> via IBus, paired with <code>Noto Sans Bengali</code> fontconfig fallback and optional English / বাংলা clock &amp; calendar formatting.</p>
    </td>
  </tr>
</table>

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    A["BIOS / UEFI Boot\nSilent GRUB + Mode-Aware Plymouth"] --> B["NOS-Greeter (LightDM)\nXorg -background none"]
    B --> C["nos-session\n0ms Override-Redirect Splash"]
    C --> D{"nos-hw-tune\nGPU Detection"}
    D -->|"Hardware GPU"| E["Compiz 0.8.18\nMagic Lamp 3D"]
    D -->|"VM / llvmpipe"| F["Openbox + Picom v12\nXRender Scale-Into-Dock"]
    E --> G["NOS Desktop Suite\nTint2 • Plank • Widgets • Control Center\nNotifications • Snip & Edit • Clipboard"]
    F --> G
    H["Signed OTA APT Repo\nhttps://nos.nsykat.com/apt/"] -->|"nos-desktop (~370 KB)\nnos-wallpapers (~4 MB)"| G
```

---

## 💻 System Requirements

| Component | Minimum Specification | Recommended Specification |
| :--- | :--- | :--- |
| **Processor** | 64-bit (`x86_64` / `amd64`) Dual-Core 1.6 GHz | 64-bit Quad-Core 2.0 GHz+ |
| **Memory (RAM)** | **2 GB RAM** (`zstd` zram + `earlyoom` + auto swapfile) | **4 GB+ RAM** (for heavy multi-tab IDE & media work) |
| **Storage** | **15 GB** available disk space | **30 GB+ SSD / NVMe** |
| **Firmware** | Legacy BIOS or UEFI (`grub-pc` & offline-cached `grub-efi-amd64`) | UEFI with GPT |
| **Graphics** | Any VESA / Intel / AMD / NVIDIA / VirtualBox / VMware / QEMU GPU | Hardware OpenGL 2.1+ GPU (enables 3D Magic Lamp) |

---

## ⌨️ Default Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Alt + Space` / `Super + Space` | Open **Spotlight** Application Launcher |
| `Super + E` | Open **File Manager** (`PCManFM` / user-selected default) |
| `Super + Return` | Open **Terminal** (`LXTerminal`) |
| `Print Screen` | Instant Full-Screen Capture directly into **NOS Snip & Edit Studio** |
| `Super + Shift + 5` / `Super + Shift + S` | Open **NOS Capture & Screen Recorder** |
| `Ctrl + Shift + Esc` | Open **NOS System Monitor** (CPU, GPU, RAM, Disk, Network) |
| `Ctrl + Alt + Delete` | Open **Power & Session** Dialog |
| `Super + Up` / `Super + M` / `Alt + F4` | Maximize / Minimize / Close Active Window |

---

## 💿 Live USB & Disk Installation

1. **Download:** Grab [`nos-1.0-amd64.iso`](https://github.com/nsykat/nos-lite-os/releases/tag/v1.0) and verify against `nos-1.0-amd64.iso.sha256`.
2. **Flash to USB:** Write the ISO in DD/ISO mode using **Rufus**, **Ventoy**, or **balenaEtcher** (or attach directly in VirtualBox / VMware / QEMU).
3. **Live Session Login** *(only needed if logging out during Live USB testing)*:
   - **Username:** `nos`
   - **Password:** `live`
4. **Install to SSD / Hard Drive:** Launch **Install NOS** from the boot menu or desktop to run the graphical **Calamares** installer (works 100% offline or online on both **BIOS** and **UEFI** systems, where you create your own account & password).

### Keeping NOS Updated (Signed OTA Repository)
Installed systems automatically check for updates in the background and display unread update badges in the top-right **Notification Center**. You can also update anytime from **NOS Menu → System Updates...** or via terminal:

```bash
sudo apt update && sudo apt upgrade -y
```

---

## 🛠️ Building from Source

- **GitHub Actions (Cloud CI):**
  - Run the [**Build NOS ISO**](.github/workflows/build-iso.yml) workflow to build `nos-1.0-amd64.iso` inside a privileged Debian Bookworm container, upload it to GitHub Release `v1.0`, and sync the SHA-256 checksum to [`website/`](website/).
  - Run the [**Publish NOS APT Update Repo**](.github/workflows/publish-apt.yml) workflow to syntax-check, package, GPG-sign, and deploy `nos-desktop` & `nos-wallpapers` to `https://nos.nsykat.com/apt/`.
- **Windows Host (WSL2 or Docker):**
  ```powershell
  .\build-windows.ps1
  # or using Docker:
  .\build-windows.ps1 -UseDocker
  ```
- **Quick Local VM Test (QEMU):**
  ```powershell
  .\test-qemu.ps1
  ```

---

## 📄 License & Third-Party Notices

- **NOS Core Scripts, Custom Apps, Themes, Configs & Website:** Licensed under the [MIT License](LICENSE) — `Copyright (c) 2026 SOFTOPARKBD`.
- **Open-Source Base System:** Debian GNU/Linux, Linux kernel, Compiz, Openbox, Picom, Plank, Tint2, PipeWire, VLC, PCManFM, Calamares, WhiteSur themes/icons, and bundled FOSS packages remain covered by their respective upstream open-source licenses.
- **Third-Party Vendor Software:** Official `.iso` builds include Google Chrome, Visual Studio Code, and WPS Office fetched from official vendor repositories during CI build; optional apps such as Google Antigravity are installed on demand by the user via **NOS Software Center**. Each remains the property of its respective vendor under its own terms.
- **Trademarks:** All trademarks and product names belong to their respective owners. References to *macOS* or *Windows* describe visual/UX inspiration only and do not imply endorsement by or affiliation with Apple Inc. or Microsoft Corporation.

<div align="center">
  <sub>Built with care by <a href="https://nsykat.com/"><strong>SOFTOPARKBD</strong></a> • <a href="https://nos.nsykat.com/">nos.nsykat.com</a></sub>
</div>
