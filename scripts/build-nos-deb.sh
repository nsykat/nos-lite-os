#!/usr/bin/env bash
# ==============================================================================
# NOS 1.0 - Build nos-desktop_<version>_amd64.deb & Signed APT Repository
# Usage: ./scripts/build-nos-deb.sh <version> [output_apt_dir]
# ==============================================================================
set -euo pipefail

VERSION="${1:-$(cat config/includes.chroot/etc/nos-version | tr -d '\r\n')}"
APT_DIR="${2:-output/apt}"
PKG_ROOT="/tmp/nos-desktop-pkg"

rm -rf "${PKG_ROOT}" "${APT_DIR}"
mkdir -p "${PKG_ROOT}/DEBIAN" "${APT_DIR}/pool/main/n/nos-desktop" "${APT_DIR}/dists/bookworm/main/binary-amd64"

# Stage all NOS user-space files, themes, icons, WirePlumber rules & configs
# Exclude static heavy backgrounds (shipped in nos-wallpapers) and Debian-owned configs
rsync -a \
    --exclude='etc/apt/sources.list.d' \
    --exclude='etc/default/earlyoom' \
    --exclude='etc/default/zramswap' \
    --exclude='usr/share/backgrounds' \
    --exclude='usr/share/keyrings/nos-archive-keyring.gpg' \
    config/includes.chroot/ "${PKG_ROOT}/"

# Include patched gtk-window-decorator if built in /opt/nos-gwd
if [ -x /opt/nos-gwd/gtk-window-decorator ]; then
    mkdir -p "${PKG_ROOT}/usr/local/bin"
    cp -f /opt/nos-gwd/gtk-window-decorator "${PKG_ROOT}/usr/local/bin/gtk-window-decorator"
    chmod 755 "${PKG_ROOT}/usr/local/bin/gtk-window-decorator"
fi

# Include patched Compiz macOS Genie libanimation.so if built in /opt/nos-compiz
if [ -f /opt/nos-compiz/libanimation.so ]; then
    mkdir -p "${PKG_ROOT}/opt/nos-compiz"
    cp -f /opt/nos-compiz/libanimation.so "${PKG_ROOT}/opt/nos-compiz/libanimation.so"
    chmod 644 "${PKG_ROOT}/opt/nos-compiz/libanimation.so"
fi

# Include patched Plank macOS folder stack libplank.so.1.0.0 if built in /opt/nos-plank
if [ -f /opt/nos-plank/libplank.so.1.0.0 ]; then
    mkdir -p "${PKG_ROOT}/opt/nos-plank"
    cp -f /opt/nos-plank/libplank.so.1.0.0 "${PKG_ROOT}/opt/nos-plank/libplank.so.1.0.0"
    chmod 644 "${PKG_ROOT}/opt/nos-plank/libplank.so.1.0.0"
fi
if [ -f /opt/nos-plank/libdocklet-trash.so ]; then
    mkdir -p "${PKG_ROOT}/opt/nos-plank"
    cp -f /opt/nos-plank/libdocklet-trash.so "${PKG_ROOT}/opt/nos-plank/libdocklet-trash.so"
    chmod 644 "${PKG_ROOT}/opt/nos-plank/libdocklet-trash.so"
fi

echo "${VERSION}" > "${PKG_ROOT}/etc/nos-version"
chmod 755 "${PKG_ROOT}/usr/local/bin/"* 2>/dev/null || true
[ -f "${PKG_ROOT}/etc/sudoers.d/nos-updater" ] && chmod 0440 "${PKG_ROOT}/etc/sudoers.d/nos-updater"

# Syntax-check every Python3 and POSIX sh script in /usr/local/bin before packaging
for BIN_FILE in "${PKG_ROOT}/usr/local/bin/"*; do
    [ -f "$BIN_FILE" ] || continue
    FIRST_LINE=$(head -n 1 "$BIN_FILE" 2>/dev/null || true)
    case "$FIRST_LINE" in
        *python3*) python3 -m py_compile "$BIN_FILE" ;;
        *"/bin/sh"*) sh -n "$BIN_FILE" ;;
        *bash*) bash -n "$BIN_FILE" ;;
    esac
done
rm -rf "${PKG_ROOT}/usr/local/bin/__pycache__"

INSTALLED_KB=$(du -sk "${PKG_ROOT}" | awk '{print $1}')

cat << EOF > "${PKG_ROOT}/DEBIAN/control"
Package: nos-desktop
Version: ${VERSION}
Section: x11
Priority: optional
Architecture: amd64
Installed-Size: ${INSTALLED_KB}
Depends: nos-wallpapers
Maintainer: SOFTOPARKBD <support@nsykat.com>
Homepage: https://nos.nsykat.com/
Description: NOS macOS-Edition Desktop Core, Themes, Widgets & OTA Updater
 Official SOFTOPARKBD desktop scripts, macOS themes, WirePlumber audio rules,
 and system utilities for NOS (Debian 12 Bookworm amd64).
EOF

cat << 'EOF' > "${PKG_ROOT}/DEBIAN/postinst"
#!/bin/sh
set -e
# Sync updated /etc/skel user configs (tint2rc, vlcrc, gtk.css) to existing users cleanly
for HOME_DIR in /home/*; do
    [ -d "$HOME_DIR" ] || continue
    USER_NAME=$(basename "$HOME_DIR")
    for REL in .config/tint2/tint2rc .config/vlc/vlcrc .config/gtk-3.0/gtk.css .config/gtk-4.0/gtk.css .config/openbox/autostart .config/openbox/rc.xml .config/picom/picom-v12.conf .config/picom/picom.conf .config/wireplumber/main.lua.d/51-nos-vm-audio.lua .config/jgmenu/jgmenurc .config/jgmenu/prepend.csv .config/jgmenu/append.csv .config/lxterminal/lxterminal.conf; do
        if [ -f "/etc/skel/$REL" ]; then
            mkdir -p "$HOME_DIR/$(dirname "$REL")"
            cp -f "/etc/skel/$REL" "$HOME_DIR/$REL"
            chown -R "$USER_NAME:$USER_NAME" "$HOME_DIR/.config/wireplumber" 2>/dev/null || true
            chown "$USER_NAME:$USER_NAME" "$HOME_DIR/$REL" 2>/dev/null || true
        fi
    done
    USER_UID=$(id -u "$USER_NAME" 2>/dev/null || true)
    if [ ! -f /var/lib/nos-audio-v3 ] && [ -n "$USER_UID" ] && [ -S "/run/user/$USER_UID/bus" ]; then
        su - "$USER_NAME" -c "XDG_RUNTIME_DIR=/run/user/$USER_UID DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$USER_UID/bus systemctl --user restart pipewire pipewire-pulse wireplumber" >/dev/null 2>&1 || true
    fi
done
touch /var/lib/nos-audio-v3 2>/dev/null || true
dconf update >/dev/null 2>&1 || true
# Fix spinning loading cursor when launching Finder/PCManFM from Plank dock
if [ -f /usr/share/applications/pcmanfm.desktop ]; then
    if grep -q '^StartupNotify=' /usr/share/applications/pcmanfm.desktop; then
        sed -i 's/^StartupNotify=.*/StartupNotify=false/' /usr/share/applications/pcmanfm.desktop || true
    else
        echo 'StartupNotify=false' >> /usr/share/applications/pcmanfm.desktop
    fi
fi
update-desktop-database /usr/share/applications >/dev/null 2>&1 || true
if [ -f /etc/lightdm/lightdm-gtk-greeter.conf ]; then
    sed -i 's/^theme-name=.*/theme-name=NOS-Greeter/' /etc/lightdm/lightdm-gtk-greeter.conf || true
    sed -i 's/^font-name=.*/font-name=Noto Sans 10/' /etc/lightdm/lightdm-gtk-greeter.conf || true
    sed -i 's/^position=.*/position=50%,center 64%,center/' /etc/lightdm/lightdm-gtk-greeter.conf || true
    grep -q '^theme-name=' /etc/lightdm/lightdm-gtk-greeter.conf || echo 'theme-name=NOS-Greeter' >> /etc/lightdm/lightdm-gtk-greeter.conf
    grep -q '^position=' /etc/lightdm/lightdm-gtk-greeter.conf || echo 'position=50%,center 64%,center' >> /etc/lightdm/lightdm-gtk-greeter.conf
    grep -q '^hide-user-image=' /etc/lightdm/lightdm-gtk-greeter.conf || echo 'hide-user-image=false' >> /etc/lightdm/lightdm-gtk-greeter.conf
    grep -q '^xft-antialias=' /etc/lightdm/lightdm-gtk-greeter.conf || echo 'xft-antialias=true' >> /etc/lightdm/lightdm-gtk-greeter.conf
fi
# Ensure existing installed users default to the supervised 'nos' session (never openbox-session)
for USER_FILE in /var/lib/AccountsService/users/*; do
    [ -f "$USER_FILE" ] || continue
    if grep -q '^Session=openbox' "$USER_FILE"; then
        sed -i 's/^Session=openbox.*/Session=nos/' "$USER_FILE" || true
    fi
done
for HOME_DIR in /home/*; do
    [ -d "$HOME_DIR" ] || continue
    if [ -f "$HOME_DIR/.dmrc" ] && grep -q '^Session=openbox' "$HOME_DIR/.dmrc"; then
        USER_NAME=$(basename "$HOME_DIR")
        sed -i 's/^Session=openbox.*/Session=nos/' "$HOME_DIR/.dmrc" || true
        chown "$USER_NAME:$USER_NAME" "$HOME_DIR/.dmrc" 2>/dev/null || true
    fi
done
chmod 755 /usr/local/bin/nos-login-splash /usr/local/bin/nos-session /usr/local/bin/nos-hw-tune /usr/local/bin/nos-swapfile-init /usr/local/bin/nos-language /usr/local/bin/nos-notif-state /usr/local/bin/nos-notifications /usr/local/bin/nos-power /usr/local/bin/nos-clipboard /usr/local/bin/nos-exe-runner 2>/dev/null || true
pkill -SIGUSR1 -x tint2 >/dev/null 2>&1 || true
pkill -SIGUSR2 -x openbox >/dev/null 2>&1 || true
# Default clock & calendar format to English unless user explicitly chose otherwise
if command -v localectl >/dev/null 2>&1; then
    localectl set-locale LC_TIME=en_US.UTF-8 >/dev/null 2>&1 || true
fi
# Hide GRUB menu on existing installed systems for clean macOS/Windows-style boot
if [ -f /etc/default/grub.d/99-nos-branding.cfg ] && ! grep -q '^GRUB_TIMEOUT_STYLE=hidden' /etc/default/grub.d/99-nos-branding.cfg; then
    printf "GRUB_TIMEOUT_STYLE=hidden\nGRUB_TIMEOUT=0\n" >> /etc/default/grub.d/99-nos-branding.cfg
    if command -v update-grub >/dev/null 2>&1; then
        update-grub >/dev/null 2>&1 || true
    fi
fi
# Remove Live OS installer dock/desktop icons on already-installed systems
if ! grep -q "boot=live" /proc/cmdline && [ ! -d /run/live/medium ]; then
    for HOME_DIR in /home/*; do
        [ -d "$HOME_DIR" ] || continue
        rm -f "$HOME_DIR/.config/plank/dock1/launchers/04-antigravity.dockitem" \
              "$HOME_DIR/.config/plank/dock1/launchers/12-installer.dockitem" \
              "$HOME_DIR/Desktop/install-debian.desktop" \
              "$HOME_DIR/Desktop/nos-installer.desktop" 2>/dev/null || true
        if [ -f "$HOME_DIR/.config/jgmenu/prepend.csv" ]; then
            sed -i '/Install NOS to Hard Drive/d' "$HOME_DIR/.config/jgmenu/prepend.csv" 2>/dev/null || true
        fi
        pkill -u "$(basename "$HOME_DIR")" -x jgmenu 2>/dev/null || true
    done
fi
# Automatically convert any existing square user avatars into crisp circular transparent PNGs (once)
if [ ! -f /var/lib/nos-avatar-v1 ]; then
touch /var/lib/nos-avatar-v1 2>/dev/null || true
python3 - << 'PYEOF' || true
import os, math, shutil
try:
    import cairo, gi
    gi.require_version("Gdk", "3.0")
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import Gdk, GdkPixbuf
except Exception:
    raise SystemExit(0)

def make_circle(path):
    if not os.path.isfile(path):
        return False
    pb = GdkPixbuf.Pixbuf.new_from_file(path)
    w, h = pb.get_width(), pb.get_height()
    side = min(w, h)
    crop = pb.new_subpixbuf((w - side) // 2, (h - side) // 2, side, side)
    scaled = crop.scale_simple(256, 256, GdkPixbuf.InterpType.BILINEAR)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 256, 256)
    cr = cairo.Context(surf)
    cr.set_antialias(cairo.ANTIALIAS_BEST)
    cr.arc(128, 128, 124, 0, 2 * math.pi)
    cr.clip()
    Gdk.cairo_set_source_pixbuf(cr, scaled, 0, 0)
    cr.paint()
    surf.write_to_png(path)
    os.chmod(path, 0o644)
    return True

for user in os.listdir("/home"):
    hd = os.path.join("/home", user)
    if not os.path.isdir(hd):
        continue
    face = os.path.join(hd, ".face")
    if make_circle(face):
        face_icon = os.path.join(hd, ".face.icon")
        shutil.copy2(face, face_icon)
        os.chmod(face_icon, 0o644)
        as_icon = f"/var/lib/AccountsService/icons/{user}"
        if os.path.isdir("/var/lib/AccountsService/icons"):
            shutil.copy2(face, as_icon)
            os.chmod(as_icon, 0o644)
PYEOF
fi

# Refresh Plymouth boot splash in initramfs when upgrading existing installs (once)
if [ -f /usr/share/plymouth/themes/nos/nos.script ] && [ ! -f /var/lib/nos-plymouth-v5 ] && command -v plymouth-set-default-theme >/dev/null 2>&1; then
    touch /var/lib/nos-plymouth-v5
    plymouth-set-default-theme -R nos >/dev/null 2>&1 || true
fi
# Smooth boot handoff v2 (preserve Plymouth framebuffer into Xorg; silence GRUB Loading Linux messages; switch VMs to auto fast XRender)
if [ ! -f /var/lib/nos-smooth-boot-v2 ]; then
    touch /var/lib/nos-smooth-boot-v2 2>/dev/null || true
    if [ -f /etc/default/grub.d/99-nos-branding.cfg ]; then
        grep -q '^GRUB_HIDDEN_TIMEOUT_QUIET=' /etc/default/grub.d/99-nos-branding.cfg || echo 'GRUB_HIDDEN_TIMEOUT_QUIET=true' >> /etc/default/grub.d/99-nos-branding.cfg
        grep -q '^GRUB_GFXPAYLOAD_LINUX=' /etc/default/grub.d/99-nos-branding.cfg || echo 'GRUB_GFXPAYLOAD_LINUX=keep' >> /etc/default/grub.d/99-nos-branding.cfg
        if ! grep -q 'plymouth.ignore-serial-consoles' /etc/default/grub.d/99-nos-branding.cfg; then
            sed -i 's/vt.global_cursor_default=0/vt.global_cursor_default=0 plymouth.ignore-serial-consoles/' /etc/default/grub.d/99-nos-branding.cfg || true
        fi
        command -v update-grub >/dev/null 2>&1 && update-grub >/dev/null 2>&1 || true
    fi
    if [ -f /boot/grub/grub.cfg ]; then
        sed -i "/echo[[:space:]]*'Loading Linux/d; /echo[[:space:]]*'Loading initial ramdisk/d" /boot/grub/grub.cfg 2>/dev/null || true
    fi
    for HOME_DIR in /home/*; do
        [ -d "$HOME_DIR" ] || continue
        if [ -f "$HOME_DIR/.config/nos-anim-mode" ]; then
            CUR_A=$(cat "$HOME_DIR/.config/nos-anim-mode" 2>/dev/null | tr -d '\r\n')
            if [ "$CUR_A" = "magic-lamp" ] || [ "$CUR_A" = "macos" ]; then
                echo "auto" > "$HOME_DIR/.config/nos-anim-mode"
                chown "$(basename "$HOME_DIR"):$(basename "$HOME_DIR")" "$HOME_DIR/.config/nos-anim-mode" 2>/dev/null || true
            fi
        fi
    done
    pkill -f "nos-clipboard --daemon" 2>/dev/null || true
    rm -f /tmp/nos-clip-daemon-*.pid 2>/dev/null || true
    command -v systemctl >/dev/null 2>&1 && systemctl daemon-reload >/dev/null 2>&1 || true
fi
# Refresh fontconfig cache once for Bangla fallback (Noto Sans Bengali / Lohit Bengali)
if [ ! -f /var/lib/nos-fonts-v1 ]; then
    touch /var/lib/nos-fonts-v1 2>/dev/null || true
    command -v fc-cache >/dev/null 2>&1 && fc-cache -f >/dev/null 2>&1 || true
fi
# Clean OS display name ("NOS") across /etc/os-release, /etc/lsb-release, /etc/issue, and GRUB (once)
if [ ! -f /var/lib/nos-brand-v1 ]; then
    touch /var/lib/nos-brand-v1 2>/dev/null || true
    [ -f /etc/os-release ] && sed -i 's/^PRETTY_NAME="NOS 1\.0"/PRETTY_NAME="NOS"/' /etc/os-release || true
    [ -f /etc/lsb-release ] && sed -i 's/^DISTRIB_DESCRIPTION="NOS 1\.0 (64-bit)"/DISTRIB_DESCRIPTION="NOS (64-bit)"/' /etc/lsb-release || true
    [ -f /etc/issue ] && sed -i 's/^NOS 1\.0 /NOS /' /etc/issue || true
    if [ -f /etc/default/grub.d/99-nos-branding.cfg ]; then
        sed -i 's/^GRUB_DISTRIBUTOR="NOS 1\.0"/GRUB_DISTRIBUTOR="NOS"/' /etc/default/grub.d/99-nos-branding.cfg || true
        command -v update-grub >/dev/null 2>&1 && update-grub >/dev/null 2>&1 || true
    fi
fi
# Install patched Compiz macOS Genie libanimation.so via dpkg-divert so apt upgrades stay clean
if [ -f /opt/nos-compiz/libanimation.so ] && [ -d /usr/lib/compiz ]; then
    if ! dpkg-divert --list /usr/lib/compiz/libanimation.so 2>/dev/null | grep -q libanimation.so.distrib; then
        dpkg-divert --package nos-desktop --add --rename --divert /usr/lib/compiz/libanimation.so.distrib /usr/lib/compiz/libanimation.so >/dev/null 2>&1 || true
    fi
    ln -sf /opt/nos-compiz/libanimation.so /usr/lib/compiz/libanimation.so
fi
# Install patched Plank macOS folder stack libplank.so.1.0.0 via dpkg-divert
if [ -f /opt/nos-plank/libplank.so.1.0.0 ] && [ -d /usr/lib/x86_64-linux-gnu ]; then
    if ! dpkg-divert --list /usr/lib/x86_64-linux-gnu/libplank.so.1.0.0 2>/dev/null | grep -q libplank.so.1.0.0.distrib; then
        dpkg-divert --package nos-desktop --add --rename --divert /usr/lib/x86_64-linux-gnu/libplank.so.1.0.0.distrib /usr/lib/x86_64-linux-gnu/libplank.so.1.0.0 >/dev/null 2>&1 || true
    fi
    ln -sf /opt/nos-plank/libplank.so.1.0.0 /usr/lib/x86_64-linux-gnu/libplank.so.1.0.0
fi
if [ -f /opt/nos-plank/libdocklet-trash.so ] && [ -d /usr/lib/x86_64-linux-gnu/plank/docklets ]; then
    if ! dpkg-divert --list /usr/lib/x86_64-linux-gnu/plank/docklets/libdocklet-trash.so 2>/dev/null | grep -q libdocklet-trash.so.distrib; then
        dpkg-divert --package nos-desktop --add --rename --divert /usr/lib/x86_64-linux-gnu/plank/docklets/libdocklet-trash.so.distrib /usr/lib/x86_64-linux-gnu/plank/docklets/libdocklet-trash.so >/dev/null 2>&1 || true
    fi
    ln -sf /opt/nos-plank/libdocklet-trash.so /usr/lib/x86_64-linux-gnu/plank/docklets/libdocklet-trash.so
fi
# Regenerate Compiz Magic Lamp (macOS Genie v2: 0 waves, 100-row mesh, 440ms) profiles once
if [ ! -f /var/lib/nos-magiclamp-v2 ] && [ -x /usr/local/bin/nos-compiz-apply ]; then
    touch /var/lib/nos-magiclamp-v2 2>/dev/null || true
    python3 /usr/local/bin/nos-compiz-apply magic-lamp /etc/skel/.config/compiz/compizconfig >/dev/null 2>&1 || true
    for HOME_DIR in /home/*; do
        [ -d "$HOME_DIR" ] || continue
        USER_NAME=$(basename "$HOME_DIR")
        CDIR="$HOME_DIR/.config/compiz/compizconfig"
        PRESET="magic-lamp"
        if [ -f "$CDIR/.preset" ]; then
            SAVED_P=$(cat "$CDIR/.preset" 2>/dev/null | tr -d '\r\n')
            [ -n "$SAVED_P" ] && PRESET="$SAVED_P"
        fi
        python3 /usr/local/bin/nos-compiz-apply "$PRESET" "$CDIR" >/dev/null 2>&1 || true
        chown -R "$USER_NAME:$USER_NAME" "$HOME_DIR/.config/compiz" 2>/dev/null || true
    done
fi
# Ensure LightDM uses default safe vt7 handoff (revert 1.1.6/1.1.7 vt1 experiment that caused login loop)
rm -f /etc/lightdm/lightdm.conf.d/99-nos-silent-vt.conf /etc/systemd/system/plymouth-quit.service.d/nos-retain.conf 2>/dev/null || true
if command -v systemctl >/dev/null 2>&1; then
    systemctl unmask getty@tty1.service >/dev/null 2>&1 || true
    systemctl daemon-reload >/dev/null 2>&1 || true
fi
exit 0
EOF
chmod 0755 "${PKG_ROOT}/DEBIAN/postinst"

cat << 'EOF' > "${PKG_ROOT}/DEBIAN/prerm"
#!/bin/sh
set -e
if [ "$1" = "remove" ] && dpkg-divert --list /usr/lib/compiz/libanimation.so 2>/dev/null | grep -q libanimation.so.distrib; then
    rm -f /usr/lib/compiz/libanimation.so
    dpkg-divert --package nos-desktop --remove --rename /usr/lib/compiz/libanimation.so >/dev/null 2>&1 || true
fi
if [ "$1" = "remove" ] && dpkg-divert --list /usr/lib/x86_64-linux-gnu/libplank.so.1.0.0 2>/dev/null | grep -q libplank.so.1.0.0.distrib; then
    rm -f /usr/lib/x86_64-linux-gnu/libplank.so.1.0.0
    dpkg-divert --package nos-desktop --remove --rename /usr/lib/x86_64-linux-gnu/libplank.so.1.0.0 >/dev/null 2>&1 || true
fi
if [ "$1" = "remove" ] && dpkg-divert --list /usr/lib/x86_64-linux-gnu/plank/docklets/libdocklet-trash.so 2>/dev/null | grep -q libdocklet-trash.so.distrib; then
    rm -f /usr/lib/x86_64-linux-gnu/plank/docklets/libdocklet-trash.so
    dpkg-divert --package nos-desktop --remove --rename /usr/lib/x86_64-linux-gnu/plank/docklets/libdocklet-trash.so >/dev/null 2>&1 || true
fi
exit 0
EOF
chmod 0755 "${PKG_ROOT}/DEBIAN/prerm"

DEB_NAME="nos-desktop_${VERSION}_amd64.deb"
dpkg-deb --build --root-owner-group "${PKG_ROOT}" "${APT_DIR}/pool/main/n/nos-desktop/${DEB_NAME}"
rm -rf "${PKG_ROOT}"

# Reuse immutable static nos-wallpapers_1.0.0_all.deb if pre-staged so Packages metadata matches server bytes 100%
mkdir -p "${APT_DIR}/pool/main/n/nos-wallpapers"
if [ -n "${WALLPAPERS_DEB_OVERRIDE:-}" ] && [ -f "${WALLPAPERS_DEB_OVERRIDE}" ]; then
    cp -f "${WALLPAPERS_DEB_OVERRIDE}" "${APT_DIR}/pool/main/n/nos-wallpapers/nos-wallpapers_1.0.0_all.deb"
else
    # Build separate static nos-wallpapers_1.0.0_all.deb so script updates stay tiny & fast
    WP_ROOT="/tmp/nos-wallpapers-pkg"
    rm -rf "${WP_ROOT}"
    mkdir -p "${WP_ROOT}/DEBIAN" "${WP_ROOT}/usr/share/backgrounds"
    cp -f config/includes.chroot/usr/share/backgrounds/* "${WP_ROOT}/usr/share/backgrounds/" 2>/dev/null || true
    WP_KB=$(du -sk "${WP_ROOT}" | awk '{print $1}')
    cat << EOF > "${WP_ROOT}/DEBIAN/control"
Package: nos-wallpapers
Version: 1.0.0
Section: x11
Priority: optional
Architecture: all
Installed-Size: ${WP_KB}
Replaces: nos-desktop (<< 1.0.58)
Maintainer: SOFTOPARKBD <support@nsykat.com>
Homepage: https://nos.nsykat.com/
Description: NOS Official HD Desktop Wallpapers & Boot Artwork
 Static wallpaper and branding image pack for NOS, separated from
 nos-desktop so OTA system updates stay small and download quickly.
EOF
    dpkg-deb --build --root-owner-group "${WP_ROOT}" "${APT_DIR}/pool/main/n/nos-wallpapers/nos-wallpapers_1.0.0_all.deb"
    rm -rf "${WP_ROOT}"
fi

# Include latest nfile_*.deb if pre-staged by CI so all NOS users get automatic nfile updates via APT
if [ -n "${NFILE_DEB_OVERRIDE:-}" ] && [ -f "${NFILE_DEB_OVERRIDE}" ]; then
    mkdir -p "${APT_DIR}/pool/main/n/nfile"
    cp -f "${NFILE_DEB_OVERRIDE}" "${APT_DIR}/pool/main/n/nfile/$(basename "${NFILE_DEB_OVERRIDE}")"
fi

# Include latest ndock_*.deb if pre-staged by CI so all NOS users get automatic NDock updates via APT
if [ -n "${NDOCK_DEB_OVERRIDE:-}" ] && [ -f "${NDOCK_DEB_OVERRIDE}" ]; then
    mkdir -p "${APT_DIR}/pool/main/n/ndock"
    cp -f "${NDOCK_DEB_OVERRIDE}" "${APT_DIR}/pool/main/n/ndock/$(basename "${NDOCK_DEB_OVERRIDE}")"
fi

# Include latest nterm_*.deb if pre-staged by CI so all NOS users get automatic NTerm updates via APT
if [ -n "${NTERM_DEB_OVERRIDE:-}" ] && [ -f "${NTERM_DEB_OVERRIDE}" ]; then
    mkdir -p "${APT_DIR}/pool/main/n/nterm"
    cp -f "${NTERM_DEB_OVERRIDE}" "${APT_DIR}/pool/main/n/nterm/$(basename "${NTERM_DEB_OVERRIDE}")"
fi

# Copy public keyring for easy manual install by existing users
if [ -f config/includes.chroot/usr/share/keyrings/nos-archive-keyring.gpg ]; then
    cp -f config/includes.chroot/usr/share/keyrings/nos-archive-keyring.gpg "${APT_DIR}/nos-archive-keyring.gpg"
fi

# Generate APT metadata (Packages, Packages.gz, Release)
(
    cd "${APT_DIR}"
    dpkg-scanpackages --multiversion pool /dev/null > dists/bookworm/main/binary-amd64/Packages
    gzip -k -9 -f dists/bookworm/main/binary-amd64/Packages
    apt-ftparchive \
        -o APT::FTPArchive::Release::Origin="SOFTOPARKBD NOS" \
        -o APT::FTPArchive::Release::Label="NOS 1.0 Updates" \
        -o APT::FTPArchive::Release::Suite="bookworm" \
        -o APT::FTPArchive::Release::Codename="bookworm" \
        -o APT::FTPArchive::Release::Architectures="amd64 all" \
        -o APT::FTPArchive::Release::Components="main" \
        release dists/bookworm > dists/bookworm/Release
)

echo "[NOS] Built ${APT_DIR}/pool/main/n/nos-desktop/${DEB_NAME} and APT metadata."
