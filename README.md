# NOS 1.0

**NOS 1.0** is a custom 64-bit (`x86_64`) Linux distribution built on **Debian 12 (`Bookworm`)**, featuring a sleek **macOS-inspired desktop**, **1 GB RAM minimum hardware optimization**, offline & online BIOS/UEFI **Calamares disk installation**, and pre-configured **Google Chrome, Visual Studio Code, Google Antigravity, and VLC**.

## Key Specifications
- **OS Name & Version:** `NOS 1.0` (`nos-1.0-amd64.iso`)
- **Base OS:** Debian 12 (`Bookworm`) `amd64` minimal (`--apt-recommends false`)
- **Desktop Shell:** macOS-style `Openbox` (`NOS-Dark` left traffic-light controls), `Tint2` 28px top bar (with **NOS Menu**, **Spotlight**, **User Profile**, and **Power / Turn Off**), `Plank` bottom dock, and `Rofi` Spotlight (`Alt + Space`).
- **Bundled Apps:** Google Chrome (Memory Saver enabled), Visual Studio Code, Google Antigravity (`agy` CLI + 1-click desktop launcher), VLC Media Player, PCManFM, FeatherPad, LXTerminal, Synaptic, and Calamares OS Installer.

## Building the Bootable `.iso`
- **Cloud (GitHub Actions):** Push to `main` on `nsykat/nos-lite-os` to automatically build and publish `nos-1.0-amd64.iso` under release `v1.0`.
- **Local Windows (WSL2 / Docker):** Run `.\build-windows.ps1` (or `.\build-windows.ps1 -UseDocker`).
