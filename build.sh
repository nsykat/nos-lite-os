#!/usr/bin/env bash
# ==============================================================================
# NOS 1.0 (64-bit Debian Bookworm, macOS Desktop) — Master ISO Build Script
# Works cleanly inside WSL2 (Debian/Ubuntu) or Docker on Windows & Linux.
# ==============================================================================
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="${PROJECT_DIR}/output"
WORK_DIR="/var/tmp/nos-live-build"
ISO_NAME="nos-1.0-amd64.iso"

if [ "$(id -u)" -ne 0 ]; then
    echo "[ERROR] Please run build.sh as root (e.g., sudo ./build.sh)"
    exit 1
fi

echo "============================================================"
echo " Building NOS 1.0 (amd64 | Debian Bookworm | 1GB RAM Ready) "
echo "============================================================"

# 1. Ensure Debian live-build dependencies are installed on the host/WSL2
export DEBIAN_FRONTEND=noninteractive
if ! command -v lb >/dev/null 2>&1; then
    echo "[1/5] Installing live-build, debootstrap, and xorriso..."
    apt-get update
    apt-get install -y live-build debootstrap squashfs-tools xorriso isolinux syslinux-efi grub-pc-bin grub-efi-amd64-bin mtools dosfstools librsvg2-bin rsync
fi

# 2. Stage inside native Linux ext4 filesystem (/var/tmp) so chroot/mknod works even when source is on Windows NTFS (/mnt/d)
echo "[2/5] Preparing clean ext4 build workspace at ${WORK_DIR}..."
rm -rf "${WORK_DIR}"
mkdir -p "${WORK_DIR}" "${OUTPUT_DIR}"

cd "${WORK_DIR}"

# 3. Initialize Debian Bookworm amd64 live-build configuration
echo "[3/5] Running lb config for NOS 1.0..."
lb config noauto \
    --architectures amd64 \
    --distribution bookworm \
    --debian-installer false \
    --archive-areas "main contrib non-free non-free-firmware" \
    --binary-images iso-hybrid \
    --chroot-squashfs-compression-type zstd \
    --apt-recommends false \
    --apt-indices false \
    --memtest none \
    --iso-application "NOS 1.0" \
    --iso-publisher "NOS Project" \
    --iso-volume "NOS_1_0" \
    --bootappend-live "boot=live components quiet splash loglevel=0 systemd.show_status=false rd.udev.log_level=3 vt.global_cursor_default=0 hostname=nos username=nos user-fullname=NOS-User swap=true"

# 4. Overlay NOS custom package lists, hooks, and macOS desktop files
echo "[4/5] Copying NOS custom configurations & fixing line endings/permissions..."
rsync -a "${PROJECT_DIR}/config/" "${WORK_DIR}/config/"

# Stage optional offline packages (e.g., Antigravity.tar.gz or custom .debs) into chroot
if [ -d "${PROJECT_DIR}/local-packages" ]; then
    mkdir -p "${WORK_DIR}/config/includes.chroot/opt/nos-local-packages"
    rsync -a "${PROJECT_DIR}/local-packages/" "${WORK_DIR}/config/includes.chroot/opt/nos-local-packages/"
fi

# Overlay pre-compiled Picom v12.5 binary (for macOS Scale-Into-Dock animations) if built in container
if [ -x /opt/picom-v12/picom ]; then
    echo "[NOS] Bundling Picom v12.5 macOS animation compositor..."
    mkdir -p "${WORK_DIR}/config/includes.chroot/usr/local/bin"
    cp -f /opt/picom-v12/picom "${WORK_DIR}/config/includes.chroot/usr/local/bin/picom-v12"
    chmod 755 "${WORK_DIR}/config/includes.chroot/usr/local/bin/picom-v12"
fi

# Strip any Windows CRLF line endings ONLY from text/script files (NEVER touch binary .png/.jpg/.deb/.gz/.xz/picom-v12 files!)
find "${WORK_DIR}/config" -type f \
    ! -name "*.png" ! -name "*.jpg" ! -name "*.jpeg" ! -name "*.svgz" ! -name "*.ico" ! -name "*.deb" ! -name "*.gz" ! -name "*.xz" ! -name "picom-v12" \
    \( -name "*.chroot" -o -name "*.binary" -o -name "*.sh" -o -name "autostart" -o -name "*rc" -o -name "themerc" -o -name "*.xml" -o -name "*.xbm" -o -name "*.theme" -o -name "*.plymouth" -o -name "*.script" -o -name "*.conf" -o -name "*.cfg" -o -name "*.rasi" -o -name "*.ini" -o -name "*.css" -o -name "*.json" -o -name "*.service" -o -name "*.desktop" -o -name "*.csv" -o -name "*.rules" -o -name ".gtkrc-2.0" \) \
    -exec sed -i 's/\r$//' {} +
for SCRIPT_FILE in "${WORK_DIR}/config/includes.chroot/usr/local/bin/"nos-*; do
    [ -f "$SCRIPT_FILE" ] && sed -i 's/\r$//' "$SCRIPT_FILE" || true
done

chmod +x "${WORK_DIR}/config/hooks/normal/"*.chroot || true
chmod +x "${WORK_DIR}/config/hooks/normal/"*.binary || true
chmod +x "${WORK_DIR}/config/includes.chroot/usr/local/bin/"* || true
chmod +x "${WORK_DIR}/config/includes.chroot/etc/skel/.config/openbox/autostart" || true

# 5. Build the bootable hybrid ISO using fast zstd SquashFS first; auto-repack with xz -b 262144 if > 1.99 GiB
echo "[5/5] Building bootable zstd SquashFS & ISO image..."
export MKSQUASHFS_OPTIONS="-b 1048576 -comp zstd -Xcompression-level 22"
lb build

# Safety guard: if zstd ISO exceeds GitHub Releases 2.00 GiB (2,147,483,648 byte) limit, auto-repack SquashFS with xz -b 262144
if [ -f "live-image-amd64.hybrid.iso" ]; then
    ISO_BYTES=$(stat -c%s "live-image-amd64.hybrid.iso")
    echo "[NOS] Built zstd ISO size: ${ISO_BYTES} bytes"
    if [ "$ISO_BYTES" -gt 2138000000 ]; then
        echo "[NOS] ISO > 1.99 GiB with zstd; cleaning transient chroot caches and repacking SquashFS with xz (256K block + x86 BCJ)..."
        rm -rf chroot/var/cache/apt/archives/*.deb chroot/var/lib/apt/lists/* chroot/tmp/* chroot/root/.cache/* 2>/dev/null || true
        mksquashfs chroot binary/live/filesystem.squashfs -noappend -b 262144 -comp xz -Xbcj x86 \
            -wildcards -e "proc/*" "sys/*" "dev/*" "run/*" "tmp/*" "var/cache/apt/*" "var/lib/apt/lists/*"
        rm -f live-image-amd64.hybrid.iso .build/binary_checksums .build/binary_iso
        lb binary_checksums
        lb binary_iso
        REPACK_BYTES=$(stat -c%s "live-image-amd64.hybrid.iso")
        echo "[NOS] Repacked xz ISO size: ${REPACK_BYTES} bytes"
    fi
fi

if [ -f "live-image-amd64.hybrid.iso" ]; then
    cp -f "live-image-amd64.hybrid.iso" "${OUTPUT_DIR}/${ISO_NAME}"
    echo "============================================================"
    echo " SUCCESS! Bootable ISO ready at:"
    echo "   ${OUTPUT_DIR}/${ISO_NAME}"
    echo "============================================================"
else
    echo "[ERROR] ISO build did not produce live-image-amd64.hybrid.iso. Check ${WORK_DIR}/build.log"
    exit 1
fi
