#!/usr/bin/env python3
"""NBar — Native NOS-only frosted dark-glass macOS menu bar (Phase 1 MVP).

Zero bamfdaemon, zero tint2 executor spawns for netspeed/clock/kbd/app-name.
Reserves top screen space via _NET_WM_STRUT_PARTIAL and integrates directly
with NOS native helpers (nos-menubar, nos-spotlight, nos-control-center, etc.).
"""
from __future__ import annotations

import datetime
import getpass
import json
import os
import signal
import subprocess
import sys
from typing import Optional

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
gi.require_version("Wnck", "3.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk, Wnck

try:
    gi.require_version("GdkX11", "3.0")
    from gi.repository import GdkX11
except Exception:
    GdkX11 = None  # type: ignore[assignment]

APP_ID = "org.nos.NBar"
SETTINGS_PATH = os.path.expanduser("~/.config/nbar/settings.json")
DEFAULT_SETTINGS = {
    "height": 28,
    "show_netspeed": True,
    "clock_24h": False,
    "opacity": 0.84,
}

CSS = b"""
window.nos-nbar-win {
    background-color: rgba(11, 16, 30, 0.84);
    border-bottom: 1px solid rgba(186, 230, 253, 0.16);
}
window.nos-nbar-win button.nbar-btn {
    background-image: none;
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 0 7px;
    min-height: 22px;
    min-width: 18px;
    box-shadow: none;
    color: #e2e8f0;
    font-family: Inter, "Noto Sans", sans-serif;
    font-size: 9.2pt;
    font-weight: 500;
}
window.nos-nbar-win button.nbar-btn:hover {
    background-color: rgba(148, 163, 184, 0.22);
    border-color: rgba(186, 230, 253, 0.18);
    color: #ffffff;
}
window.nos-nbar-win button.nbar-app {
    font-weight: 700;
    color: #f8fafc;
}
window.nos-nbar-win button.nbar-kbd {
    background-color: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.28);
    border-radius: 5px;
    padding: 0 6px;
    min-height: 19px;
    font-size: 8.2pt;
    font-weight: 700;
    color: #e2e8f0;
}
window.nos-nbar-win .nbar-net {
    color: #93c5fd;
    font-family: "Inter", monospace;
    font-size: 8.1pt;
    font-weight: 600;
    padding: 0 6px;
}
window.nos-nbar-win .nbar-clock {
    font-weight: 600;
    color: #f1f5f9;
}
window.nos-nbar-win .nbar-unread {
    color: #fb7185;
    font-size: 7.8pt;
    font-weight: 700;
}
window.nos-nbar-cal-pop {
    background-color: transparent;
    border: none;
}
window.nos-nbar-cal-pop .nbar-pop-card {
    background-color: rgba(13, 19, 36, 0.94);
    border: 1px solid rgba(186, 230, 253, 0.22);
    border-radius: 14px;
    padding: 12px;
}
window.nos-nbar-cal-pop button {
    background-image: none;
    background-color: rgba(30, 41, 59, 0.88);
    color: #e2e8f0;
    border: 1px solid rgba(148, 163, 184, 0.26);
    border-radius: 8px;
    padding: 5px 10px;
    font-weight: 600;
}
window.nos-nbar-cal-pop button:hover {
    background-color: #2563eb;
    border-color: #60a5fa;
    color: #ffffff;
}
window.nos-nbar-cal-pop calendar {
    background-color: transparent;
    color: #e2e8f0;
    border: none;
}
window.nos-nbar-cal-pop calendar:selected {
    background-color: #2563eb;
    color: #ffffff;
    border-radius: 6px;
}
menu.nbar-menu {
    background-color: rgba(15, 22, 39, 0.96);
    border: 1px solid rgba(186, 230, 253, 0.22);
    border-radius: 10px;
    padding: 5px;
}
menu.nbar-menu > menuitem {
    border-radius: 6px;
    padding: 4px 10px;
    color: #f1f5f9;
}
menu.nbar-menu > menuitem:hover {
    background-color: #2563eb;
    color: #ffffff;
}
"""

_APP_NAME_MAP = {
    "org.nos.nfile": "nfile",
    "nfile": "nfile",
    "nfile-desktop": "Desktop",
    "org.nos.nterm": "NTerm",
    "nterm": "NTerm",
    "google-chrome": "Chrome",
    "chromium": "Chromium",
    "code": "VS Code",
    "lxterminal": "Terminal",
    "vlc": "VLC",
    "wps": "WPS Writer",
    "et": "WPS Sheets",
    "wpp": "WPS Slides",
    "featherpad": "Notes",
    "pcmanfm": "Files",
}

_IGNORED_APP_CLASSES = {
    "nos-menubar",
    "nos-spotlight",
    "nos-control-center",
    "nos-notifications",
    "nos-power",
    "org.nos.nbar",
    "nbar",
    "org.nos.ndock",
    "ndock",
    "tint2",
    "plank",
}


def load_settings() -> dict:
    data = dict(DEFAULT_SETTINGS)
    if os.path.isfile(SETTINGS_PATH):
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as fh:
                loaded = json.load(fh)
            if isinstance(loaded, dict):
                data.update(loaded)
        except Exception:
            pass
    return data


def _spawn(cmd: list[str]) -> None:
    try:
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def _load_icon_widget(path: str, fallback_icon: str, size: int) -> Gtk.Image:
    if path and os.path.isfile(path):
        try:
            pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, size, size, True)
            return Gtk.Image.new_from_pixbuf(pb)
        except Exception:
            pass
    img = Gtk.Image.new_from_icon_name(fallback_icon, Gtk.IconSize.MENU)
    img.set_pixel_size(size)
    return img


def _read_net_totals() -> tuple[int, int]:
    rx_sum = 0
    tx_sum = 0
    try:
        with open("/proc/net/dev", "r", encoding="utf-8") as fh:
            for line in fh.readlines()[2:]:
                if ":" not in line:
                    continue
                iface, rest = line.split(":", 1)
                if iface.strip() == "lo":
                    continue
                parts = rest.split()
                if len(parts) >= 10:
                    rx_sum += int(parts[0])
                    tx_sum += int(parts[8])
    except Exception:
        pass
    return rx_sum, tx_sum


def _fmt_rate(bps: float) -> str:
    kb = bps / 1024.0
    if kb >= 1024.0:
        return f"{kb / 1024.0:.1f}M"
    return f"{int(round(kb))}K"


def _set_strut_top(win: Gtk.Window, x: int, y: int, width: int, height: int) -> None:
    gdk_win = win.get_window()
    if gdk_win is None or GdkX11 is None:
        return
    try:
        xid = int(gdk_win.get_xid())
    except Exception:
        return
    top_reserve = max(0, int(y + height))
    end_x = max(0, int(x + width - 1))
    start_x = max(0, int(x))
    partial = f"0, 0, {top_reserve}, 0, 0, 0, 0, 0, {start_x}, {end_x}, 0, 0"
    simple = f"0, 0, {top_reserve}, 0"
    try:
        subprocess.Popen(
            ["xprop", "-id", str(xid), "-f", "_NET_WM_STRUT_PARTIAL", "32c", "-set", "_NET_WM_STRUT_PARTIAL", partial],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.Popen(
            ["xprop", "-id", str(xid), "-f", "_NET_WM_STRUT", "32c", "-set", "_NET_WM_STRUT", simple],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass


class CalendarPopup(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(type=Gtk.WindowType.POPUP)
        self.set_decorated(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.set_app_paintable(True)
        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual is not None and screen.is_composited():
            self.set_visual(visual)
        self.get_style_context().add_class("nos-nbar-cal-pop")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.get_style_context().add_class("nbar-pop-card")
        cal = Gtk.Calendar()
        box.pack_start(cal, True, True, 0)
        self.add(box)
        self.connect("button-press-event", self._on_btn)

    def _on_btn(self, _w, ev: Gdk.EventButton) -> bool:
        alloc = self.get_allocation()
        if ev.x < 0 or ev.y < 0 or ev.x > alloc.width or ev.y > alloc.height:
            self.close_pop()
            return True
        return False

    def close_pop(self) -> None:
        try:
            seat = self.get_display().get_default_seat()
            if seat is not None:
                seat.ungrab()
        except Exception:
            pass
        self.hide()

    def toggle_at(self, anchor_x: int, top_y: int) -> None:
        if self.get_visible():
            self.close_pop()
            return
        self.show_all()
        pw = self.get_preferred_size()[1].width
        sw = self.get_screen().get_width()
        px = max(8, min(sw - pw - 8, anchor_x - pw // 2))
        self.move(px, top_y + 4)
        try:
            seat = self.get_display().get_default_seat()
            if seat is not None and self.get_window() is not None:
                seat.grab(self.get_window(), Gdk.SeatCapabilities.ALL, True, None, None, None, None)
        except Exception:
            pass


class VolumePopup(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(type=Gtk.WindowType.POPUP)
        self.set_decorated(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.set_app_paintable(True)
        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual is not None and screen.is_composited():
            self.set_visual(visual)
        self.get_style_context().add_class("nos-nbar-cal-pop")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.get_style_context().add_class("nbar-pop-card")
        box.set_size_request(210, -1)
        self._hdr = Gtk.Label(label="Sound", xalign=0)
        self._hdr.get_style_context().add_class("nbar-clock")
        box.pack_start(self._hdr, False, False, 0)
        self._scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 2)
        self._scale.set_draw_value(True)
        self._scale.connect("value-changed", self._on_change)
        box.pack_start(self._scale, False, False, 0)
        self._mute_btn = Gtk.Button(label="Mute / Unmute")
        self._mute_btn.connect("clicked", lambda *_: _spawn(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "toggle"]))
        box.pack_start(self._mute_btn, False, False, 0)
        self.add(box)
        self.connect("button-press-event", self._on_btn)

    def _on_change(self, scale: Gtk.Scale) -> None:
        pct = int(scale.get_value())
        _spawn(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{pct}%"])

    def _on_btn(self, _w, ev: Gdk.EventButton) -> bool:
        alloc = self.get_allocation()
        if ev.x < 0 or ev.y < 0 or ev.x > alloc.width or ev.y > alloc.height:
            self.close_pop()
            return True
        return False

    def close_pop(self) -> None:
        try:
            seat = self.get_display().get_default_seat()
            if seat is not None:
                seat.ungrab()
        except Exception:
            pass
        self.hide()

    def toggle_at(self, anchor_x: int, top_y: int) -> None:
        if self.get_visible():
            self.close_pop()
            return
        try:
            out = subprocess.check_output(["pactl", "get-sink-volume", "@DEFAULT_SINK@"], text=True, stderr=subprocess.DEVNULL)
            for tok in out.split():
                if tok.endswith("%"):
                    self._scale.set_value(max(0, min(100, int(tok.rstrip("%")))))
                    break
        except Exception:
            pass
        self.show_all()
        pw = self.get_preferred_size()[1].width
        sw = self.get_screen().get_width()
        px = max(8, min(sw - pw - 8, anchor_x - pw // 2))
        self.move(px, top_y + 4)
        try:
            seat = self.get_display().get_default_seat()
            if seat is not None and self.get_window() is not None:
                seat.grab(self.get_window(), Gdk.SeatCapabilities.ALL, True, None, None, None, None)
        except Exception:
            pass


class NetworkPopup(Gtk.Window):
    """Frosted dark-glass macOS-style Network / Wi-Fi popover for NBar."""

    def __init__(self) -> None:
        super().__init__(type=Gtk.WindowType.POPUP)
        self.set_decorated(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.set_app_paintable(True)
        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual is not None and screen.is_composited():
            self.set_visual(visual)
        self.get_style_context().add_class("nos-nbar-cal-pop")
        self._box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self._box.get_style_context().add_class("nbar-pop-card")
        self._box.set_size_request(260, -1)
        self.add(self._box)
        self.connect("button-press-event", self._on_btn)

    def _on_btn(self, _w, ev: Gdk.EventButton) -> bool:
        alloc = self.get_allocation()
        if ev.x < 0 or ev.y < 0 or ev.x > alloc.width or ev.y > alloc.height:
            self.close_pop()
            return True
        return False

    def close_pop(self) -> None:
        try:
            seat = self.get_display().get_default_seat()
            if seat is not None:
                seat.ungrab()
        except Exception:
            pass
        self.hide()

    def _populate(self) -> None:
        for ch in self._box.get_children():
            self._box.remove(ch)

        hdr = Gtk.Label(label="Network", xalign=0)
        hdr.get_style_context().add_class("nbar-clock")
        self._box.pack_start(hdr, False, False, 0)

        # Active connections via nmcli
        active_lines: list[str] = []
        try:
            out = subprocess.check_output(
                ["nmcli", "-t", "-f", "NAME,TYPE,DEVICE", "connection", "show", "--active"],
                text=True, stderr=subprocess.DEVNULL, timeout=2,
            )
            active_lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
        except Exception:
            pass

        if active_lines:
            for ln in active_lines:
                parts = ln.split(":")
                cname = parts[0] if parts else "Connected"
                ctype = parts[1] if len(parts) > 1 else ""
                cdev = parts[2] if len(parts) > 2 else ""
                if cname == "lo" or cdev == "lo" or "loopback" in ctype.lower():
                    continue
                icon_nm = "network-wireless-symbolic" if "wireless" in ctype else "network-wired-symbolic"
                row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
                img = Gtk.Image.new_from_icon_name(icon_nm, Gtk.IconSize.MENU)
                img.set_pixel_size(16)
                row.pack_start(img, False, False, 0)
                lbl = Gtk.Label(label=cname, xalign=0)
                lbl.get_style_context().add_class("nbar-clock")
                row.pack_start(lbl, True, True, 0)
                st = Gtk.Label(label="Connected")
                st.get_style_context().add_class("nbar-net")
                row.pack_end(st, False, False, 0)
                self._box.pack_start(row, False, False, 0)
        else:
            off_lbl = Gtk.Label(label="Not connected", xalign=0)
            off_lbl.get_style_context().add_class("nbar-net")
            self._box.pack_start(off_lbl, False, False, 0)

        # Wi-Fi networks (only if Wi-Fi radio/device present)
        try:
            wout = subprocess.check_output(
                ["nmcli", "-t", "-f", "IN-USE,SSID,SIGNAL", "dev", "wifi", "list"],
                text=True, stderr=subprocess.DEVNULL, timeout=2,
            )
            seen: set[str] = set()
            wifi_rows: list[tuple[str, str, bool]] = []
            for ln in wout.splitlines():
                parts = ln.split(":")
                if len(parts) < 3 or not parts[1].strip():
                    continue
                ssid = parts[1].strip()
                if ssid in seen:
                    continue
                seen.add(ssid)
                wifi_rows.append((ssid, parts[2].strip(), parts[0].strip() == "*"))
                if len(wifi_rows) >= 6:
                    break
            if wifi_rows:
                self._box.pack_start(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL), False, False, 2)
                wlbl = Gtk.Label(label="Wi-Fi Networks", xalign=0)
                wlbl.get_style_context().add_class("nbar-net")
                self._box.pack_start(wlbl, False, False, 0)
                for ssid, sig, in_use in wifi_rows:
                    btn = Gtk.Button()
                    btn.set_relief(Gtk.ReliefStyle.NONE)
                    hb = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
                    mark = "● " if in_use else "   "
                    hb.pack_start(Gtk.Label(label=f"{mark}{ssid}", xalign=0), True, True, 0)
                    hb.pack_end(Gtk.Label(label=f"{sig}%"), False, False, 0)
                    btn.add(hb)
                    btn.connect(
                        "clicked",
                        lambda _b, s=ssid: (self.close_pop(), _spawn(["nmcli", "dev", "wifi", "connect", s])),
                    )
                    self._box.pack_start(btn, False, False, 0)
        except Exception:
            pass

        self._box.pack_start(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL), False, False, 2)
        adv_btn = Gtk.Button(label="Network Settings…")
        adv_btn.connect("clicked", lambda *_: (self.close_pop(), _spawn(["nm-connection-editor"])))
        self._box.pack_start(adv_btn, False, False, 0)

    def toggle_at(self, anchor_x: int, top_y: int) -> None:
        if self.get_visible():
            self.close_pop()
            return
        self._populate()
        self.resize(1, 1)
        self.show_all()
        pw = self.get_preferred_size()[1].width
        sw = self.get_screen().get_width()
        px = max(8, min(sw - pw - 8, anchor_x - pw // 2))
        self.move(px, top_y + 4)
        try:
            seat = self.get_display().get_default_seat()
            if seat is not None and self.get_window() is not None:
                seat.grab(self.get_window(), Gdk.SeatCapabilities.ALL, True, None, None, None, None)
        except Exception:
            pass


class NBarWindow(Gtk.ApplicationWindow):
    def __init__(self, app: Gtk.Application) -> None:
        super().__init__(application=app, title="NBar")
        self.settings = load_settings()
        self._bar_h = max(24, min(36, int(self.settings.get("height", 28))))
        self._resize_timer = 0
        self._cal = CalendarPopup()
        self._vol = VolumePopup()
        self._net = NetworkPopup()
        self._prev_rx, self._prev_tx = _read_net_totals()
        self._uid = os.getuid()
        self._kbd_file = f"/tmp/nos-kbd-{self._uid}.mode"
        self._notif_file = os.path.expanduser("~/.local/state/nos-notifications.json")

        self.set_type_hint(Gdk.WindowTypeHint.DOCK)
        self.set_decorated(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.set_app_paintable(True)
        self.stick()
        self.get_style_context().add_class("nos-nbar-win")

        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual is not None and screen.is_composited():
            self.set_visual(visual)
        screen.connect("size-changed", lambda *_: self._schedule_reposition())
        screen.connect("monitors-changed", lambda *_: self._schedule_reposition())

        self._build_ui()
        self._init_wnck()
        self.connect("realize", lambda *_: self._reposition())
        self.connect("map-event", lambda *_: (self._reposition(), False)[-1])
        GLib.timeout_add(350, lambda: (self._reposition(), False)[-1])
        GLib.timeout_add(1200, lambda: (self._reposition(), False)[-1])

        self._tick_clock()
        self._tick_status()
        GLib.timeout_add_seconds(1, self._tick_clock)
        GLib.timeout_add_seconds(2, self._tick_status)

    def _mk_btn(self, label: str = "", icon_path: str = "", fallback_icon: str = "", icon_sz: int = 15, cb=None, extra_cls: str = "") -> Gtk.Button:
        btn = Gtk.Button()
        btn.set_relief(Gtk.ReliefStyle.NONE)
        btn.set_can_focus(False)
        ctx = btn.get_style_context()
        ctx.add_class("nbar-btn")
        if extra_cls:
            ctx.add_class(extra_cls)
        if icon_path or fallback_icon:
            img = _load_icon_widget(icon_path, fallback_icon, icon_sz)
            if label:
                box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
                box.pack_start(img, False, False, 0)
                box.pack_start(Gtk.Label(label=label), False, False, 0)
                btn.add(box)
            else:
                btn.add(img)
        else:
            btn.set_label(label)
        if cb is not None:
            btn.connect("clicked", lambda w: cb(w))
        return btn

    def _build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=2)
        root.set_margin_start(6)
        root.set_margin_end(6)
        root.set_valign(Gtk.Align.CENTER)
        self.add(root)

        # LEFT: NOS logo + active app name + macOS menus
        left = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=1)
        left.set_valign(Gtk.Align.CENTER)
        self._logo_btn = self._mk_btn(
            icon_path="/usr/share/pixmaps/nos-logo.png",
            fallback_icon="start-here",
            icon_sz=17,
            cb=self._show_nos_menu,
        )
        left.pack_start(self._logo_btn, False, False, 0)

        self._app_btn = self._mk_btn(
            label="Desktop",
            cb=self._show_active_app_menu,
            extra_cls="nbar-app",
        )
        left.pack_start(self._app_btn, False, False, 2)

        for key, title in (
            ("file", "File"),
            ("edit", "Edit"),
            ("view", "View"),
            ("go", "Go"),
            ("window", "Window"),
            ("help", "Help"),
        ):
            left.pack_start(
                self._mk_btn(label=title, cb=lambda _w, k=key: _spawn(["/usr/local/bin/nos-menubar", k])),
                False, False, 0,
            )
        root.pack_start(left, False, False, 0)

        # CENTER spacer
        root.pack_start(Gtk.Box(), True, True, 0)

        # RIGHT: Netspeed, Keyboard, Volume, Network, Battery, Search, CC, Bell, Clock, User, Power
        right = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=2)
        right.set_valign(Gtk.Align.CENTER)

        self._net_lbl = Gtk.Label(label="↓ 0K  ↑ 0K")
        self._net_lbl.get_style_context().add_class("nbar-net")
        if bool(self.settings.get("show_netspeed", True)):
            right.pack_start(self._net_lbl, False, False, 2)

        self._kbd_btn = self._mk_btn(
            label="EN",
            cb=lambda *_: _spawn(["/usr/local/bin/nos-kbd", "--menu"]),
            extra_cls="nbar-kbd",
        )
        self._kbd_btn.set_tooltip_text("Keyboard Layout (EN / বাংলা)")
        right.pack_start(self._kbd_btn, False, False, 2)

        vol_btn = self._mk_btn(
            fallback_icon="audio-volume-high-symbolic",
            icon_sz=15,
            cb=self._on_vol_clicked,
        )
        vol_btn.add_events(Gdk.EventMask.SCROLL_MASK)
        vol_btn.connect("scroll-event", self._on_vol_scroll)
        vol_btn.set_tooltip_text("Sound (scroll to adjust volume)")
        right.pack_start(vol_btn, False, False, 0)

        self._net_btn = self._mk_btn(
            fallback_icon="network-wired-symbolic",
            icon_sz=15,
            cb=self._on_net_clicked,
        )
        self._net_btn.set_tooltip_text("Network")
        right.pack_start(self._net_btn, False, False, 0)

        self._bat_lbl = Gtk.Label(label="")
        self._bat_lbl.get_style_context().add_class("nbar-net")
        self._bat_btn = self._mk_btn(
            fallback_icon="battery-good-symbolic",
            icon_sz=15,
            cb=lambda *_: _spawn(["/usr/local/bin/nos-control-center"]),
        )
        bat_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=3)
        bat_img = Gtk.Image.new_from_icon_name("battery-good-symbolic", Gtk.IconSize.MENU)
        bat_img.set_pixel_size(15)
        bat_box.pack_start(bat_img, False, False, 0)
        bat_box.pack_start(self._bat_lbl, False, False, 0)
        self._bat_btn.remove(self._bat_btn.get_child()) if self._bat_btn.get_child() else None
        self._bat_btn.add(bat_box)
        self._bat_btn.set_tooltip_text("Battery")
        self._bat_btn.set_no_show_all(True)
        right.pack_start(self._bat_btn, False, False, 0)

        self._bt_btn = self._mk_btn(
            fallback_icon="bluetooth-active-symbolic",
            icon_sz=15,
            cb=lambda *_: _spawn(["blueman-manager"]),
        )
        self._bt_btn.set_tooltip_text("Bluetooth")
        self._bt_btn.set_no_show_all(True)
        right.pack_start(self._bt_btn, False, False, 0)

        search_btn = self._mk_btn(
            icon_path="/usr/share/pixmaps/nos-search.svg",
            fallback_icon="system-search-symbolic",
            icon_sz=15,
            cb=lambda *_: _spawn(["/usr/local/bin/nos-spotlight"]),
        )
        search_btn.set_tooltip_text("Spotlight Search")
        right.pack_start(search_btn, False, False, 0)

        cc_btn = self._mk_btn(
            icon_path="/usr/share/pixmaps/nos-cc.svg",
            fallback_icon="preferences-system-symbolic",
            icon_sz=15,
            cb=lambda *_: _spawn(["/usr/local/bin/nos-control-center"]),
        )
        cc_btn.set_tooltip_text("Control Center")
        right.pack_start(cc_btn, False, False, 0)

        self._bell_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=2)
        self._bell_img = _load_icon_widget("/usr/share/pixmaps/nos-bell.svg", "preferences-system-notifications-symbolic", 15)
        self._bell_lbl = Gtk.Label(label="")
        self._bell_lbl.get_style_context().add_class("nbar-unread")
        self._bell_box.pack_start(self._bell_img, False, False, 0)
        self._bell_box.pack_start(self._bell_lbl, False, False, 0)
        bell_btn = self._mk_btn(cb=lambda *_: _spawn(["/usr/local/bin/nos-notifications"]))
        bell_btn.remove(bell_btn.get_child()) if bell_btn.get_child() else None
        bell_btn.add(self._bell_box)
        bell_btn.set_tooltip_text("Notifications")
        right.pack_start(bell_btn, False, False, 0)

        self._clock_btn = self._mk_btn(
            label="—",
            cb=self._on_clock_clicked,
            extra_cls="nbar-clock",
        )
        right.pack_start(self._clock_btn, False, False, 2)

        username = getpass.getuser()
        user_btn = self._mk_btn(
            label=username,
            icon_path="/usr/share/pixmaps/nos-user.svg",
            fallback_icon="avatar-default-symbolic",
            icon_sz=15,
            cb=lambda *_: _spawn(["/usr/local/bin/nos-profile"]),
        )
        right.pack_start(user_btn, False, False, 0)

        pwr_btn = self._mk_btn(
            icon_path="/usr/share/pixmaps/nos-power.svg",
            fallback_icon="system-shutdown-symbolic",
            icon_sz=15,
            cb=lambda *_: _spawn(["/usr/local/bin/nos-power"]),
        )
        pwr_btn.set_tooltip_text("Power")
        right.pack_start(pwr_btn, False, False, 0)

        root.pack_start(right, False, False, 0)

    def _on_vol_scroll(self, _w: Gtk.Widget, ev: Gdk.EventScroll) -> bool:
        if ev.direction == Gdk.ScrollDirection.UP:
            _spawn(["pactl", "set-sink-volume", "@DEFAULT_SINK@", "+5%"])
            return True
        if ev.direction == Gdk.ScrollDirection.DOWN:
            _spawn(["pactl", "set-sink-volume", "@DEFAULT_SINK@", "-5%"])
            return True
        return False

    def _show_active_app_menu(self, widget: Gtk.Widget) -> None:
        win = None
        if self._wnck is not None:
            try:
                cand = self._wnck.get_active_window()
                if cand is not None and cand.get_window_type() not in (
                    Wnck.WindowType.DESKTOP,
                    Wnck.WindowType.DOCK,
                ):
                    win = cand
            except Exception:
                win = None
        if win is None:
            _spawn(["/usr/local/bin/nos-menubar", "finder"])
            return

        app_name = self._app_btn.get_label() or "App"
        ts = Gtk.get_current_event_time() or Gdk.CURRENT_TIME
        menu = Gtk.Menu()
        menu.get_style_context().add_class("nbar-menu")

        mi_new = Gtk.MenuItem(label=f"New {app_name} Window" if app_name == "nfile" else f"Bring {app_name} to Front")
        mi_new.connect("activate", lambda *_: _spawn(["nfile"]) if app_name == "nfile" else win.activate(ts))
        menu.append(mi_new)

        menu.append(Gtk.SeparatorMenuItem())

        mi_min = Gtk.MenuItem(label=f"Hide {app_name}")
        mi_min.connect("activate", lambda *_: win.minimize())
        menu.append(mi_min)

        is_max = False
        try:
            is_max = win.is_maximized()
        except Exception:
            pass
        mi_max = Gtk.MenuItem(label="Restore Window" if is_max else "Maximize Window")
        mi_max.connect("activate", lambda *_: win.unmaximize() if is_max else win.maximize())
        menu.append(mi_max)

        menu.append(Gtk.SeparatorMenuItem())

        mi_quit = Gtk.MenuItem(label=f"Quit {app_name}")
        mi_quit.connect("activate", lambda *_: win.close(ts))
        menu.append(mi_quit)

        menu.show_all()
        menu.popup_at_widget(widget, Gdk.Gravity.SOUTH_WEST, Gdk.Gravity.NORTH_WEST, None)

    def _show_nos_menu(self, widget: Gtk.Widget) -> None:
        menu = Gtk.Menu()
        menu.get_style_context().add_class("nbar-menu")
        items = [
            ("About NOS", ["/usr/local/bin/nos-about"]),
            None,
            ("Control Center…", ["/usr/local/bin/nos-control-center"]),
            ("Desktop & Dock Settings…", ["/usr/local/bin/nos-dock-settings"]),
            ("System Updates…", ["/usr/local/bin/nos-updater"]),
            ("Software Center…", ["/usr/local/bin/nos-software-center"]),
            None,
            ("System Monitor", ["/usr/local/bin/nos-monitor"]),
            ("Terminal", ["nterm" if __import__("shutil").which("nterm") else "lxterminal"]),
            None,
            ("Log Out…", ["/usr/local/bin/nos-logout"]),
            ("Restart / Shut Down…", ["/usr/local/bin/nos-power"]),
        ]
        for entry in items:
            if entry is None:
                menu.append(Gtk.SeparatorMenuItem())
            else:
                lbl, cmd = entry
                mi = Gtk.MenuItem(label=lbl)
                mi.connect("activate", lambda _m, c=cmd: _spawn(c))
                menu.append(mi)
        menu.show_all()
        menu.popup_at_widget(widget, Gdk.Gravity.SOUTH_WEST, Gdk.Gravity.NORTH_WEST, None)

    def _on_clock_clicked(self, widget: Gtk.Widget) -> None:
        self._vol.close_pop()
        self._net.close_pop()
        alloc = widget.get_allocation()
        wx, wy = self.get_position()
        self._cal.toggle_at(wx + alloc.x + alloc.width // 2, wy + self._bar_h)

    def _on_vol_clicked(self, widget: Gtk.Widget) -> None:
        self._cal.close_pop()
        self._net.close_pop()
        alloc = widget.get_allocation()
        wx, wy = self.get_position()
        self._vol.toggle_at(wx + alloc.x + alloc.width // 2, wy + self._bar_h)

    def _on_net_clicked(self, widget: Gtk.Widget) -> None:
        self._cal.close_pop()
        self._vol.close_pop()
        alloc = widget.get_allocation()
        wx, wy = self.get_position()
        self._net.toggle_at(wx + alloc.x + alloc.width // 2, wy + self._bar_h)

    def _init_wnck(self) -> None:
        self._wnck: Optional[Wnck.Screen] = Wnck.Screen.get_default()
        if self._wnck is None:
            return
        self._wnck.force_update()
        self._wnck.connect("active-window-changed", lambda *_: self._update_active_app())
        self._update_active_app()

    def _update_active_app(self) -> None:
        name = None
        if self._wnck is not None:
            try:
                win = self._wnck.get_active_window()
                if win is not None:
                    rn = (win.get_class_instance_name() or "").lower()
                    rc = (win.get_class_group_name() or "").strip()
                    if rn in _IGNORED_APP_CLASSES or rc.lower() in _IGNORED_APP_CLASSES:
                        return  # Keep previous real app name while NOS menu/popup is open
                    if win.get_window_type() in (Wnck.WindowType.DESKTOP, Wnck.WindowType.DOCK):
                        name = "Desktop"
                    else:
                        name = _APP_NAME_MAP.get(rn) or _APP_NAME_MAP.get(rc.lower()) or rc or rn or "NOS"
            except Exception:
                name = "Desktop"
        self._app_btn.set_label((name or "Desktop")[:22])

    def _schedule_reposition(self) -> None:
        if self._resize_timer:
            GLib.source_remove(self._resize_timer)

        def _do() -> bool:
            self._resize_timer = 0
            self._reposition()
            return False

        self._resize_timer = GLib.timeout_add(120, _do)

    def _reposition(self) -> None:
        display = self.get_display()
        gx, gy, gw = 0, 0, self.get_screen().get_width()
        if display is not None:
            try:
                mon = display.get_primary_monitor() or display.get_monitor(0)
                if mon is not None:
                    geo = mon.get_geometry()
                    if geo.width > 0:
                        gx, gy, gw = geo.x, geo.y, geo.width
            except Exception:
                pass
        self.set_size_request(gw, self._bar_h)
        self.resize(gw, self._bar_h)
        self.move(gx, gy)
        _set_strut_top(self, gx, gy, gw, self._bar_h)

    def _tick_clock(self) -> bool:
        now = datetime.datetime.now()
        fmt = "%a %b %-d  %H:%M" if bool(self.settings.get("clock_24h", False)) else "%a %b %-d  %-I:%M %p"
        try:
            text = now.strftime(fmt)
        except Exception:
            text = now.strftime("%a %b %d  %I:%M %p")
        self._clock_btn.set_label(text)
        return True

    def _tick_status(self) -> bool:
        # Netspeed (zero subprocess spawn)
        if bool(self.settings.get("show_netspeed", True)):
            rx, tx = _read_net_totals()
            drx = max(0, (rx - self._prev_rx) / 2.0)
            dtx = max(0, (tx - self._prev_tx) / 2.0)
            self._prev_rx, self._prev_tx = rx, tx
            self._net_lbl.set_text(f"↓ {_fmt_rate(drx)}  ↑ {_fmt_rate(dtx)}")

        # Keyboard layout mode
        try:
            if os.path.isfile(self._kbd_file):
                mode = open(self._kbd_file, "r", encoding="utf-8").read().strip() or "EN"
                self._kbd_btn.set_label(mode)
        except Exception:
            pass

        # Notification unread badge
        unread = 0
        try:
            if os.path.isfile(self._notif_file):
                st = json.load(open(self._notif_file, "r", encoding="utf-8"))
                unread = int(st.get("unread", 0) or 0)
        except Exception:
            unread = 0
        icon_path = "/usr/share/pixmaps/nos-bell-unread.svg" if unread > 0 else "/usr/share/pixmaps/nos-bell.svg"
        if os.path.isfile(icon_path):
            try:
                self._bell_img.set_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(icon_path, 15, 15, True))
            except Exception:
                pass
        self._bell_lbl.set_text(str(unread) if unread > 0 else "")

        # Battery visibility + percentage (laptops only)
        bat_pct = None
        if os.path.isdir("/sys/class/power_supply"):
            for nm in os.listdir("/sys/class/power_supply"):
                if nm.startswith("BAT"):
                    cap_f = f"/sys/class/power_supply/{nm}/capacity"
                    try:
                        bat_pct = open(cap_f, "r", encoding="utf-8").read().strip()
                    except Exception:
                        bat_pct = ""
                    break
        if bat_pct is not None:
            self._bat_lbl.set_text(f"{bat_pct}%" if bat_pct else "")
            self._bat_btn.show_all()
        else:
            self._bat_btn.hide()

        # Dynamic Network icon (wired / wireless / offline)
        try:
            nout = subprocess.check_output(
                ["nmcli", "-t", "-f", "TYPE,STATE", "device"],
                text=True, stderr=subprocess.DEVNULL, timeout=1,
            )
            net_icon = "network-offline-symbolic"
            for ln in nout.splitlines():
                if ":connected" in ln:
                    if ln.startswith("wifi:"):
                        net_icon = "network-wireless-symbolic"
                        break
                    if ln.startswith("ethernet:"):
                        net_icon = "network-wired-symbolic"
            nimg = self._net_btn.get_child()
            if isinstance(nimg, Gtk.Image):
                nimg.set_from_icon_name(net_icon, Gtk.IconSize.MENU)
                nimg.set_pixel_size(15)
        except Exception:
            pass

        # Bluetooth visibility (only when adapter exists)
        has_bt = os.path.isdir("/sys/class/bluetooth") and any(n.startswith("hci") for n in os.listdir("/sys/class/bluetooth"))
        self._bt_btn.set_visible(has_bt)
        return True


class NBarApp(Gtk.Application):
    def __init__(self) -> None:
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.FLAGS_NONE)
        self._win: Optional[NBarWindow] = None

    def do_startup(self) -> None:
        Gtk.Application.do_startup(self)
        cfg = load_settings()
        op = max(0.55, min(1.0, float(cfg.get("opacity", 0.84))))
        css_data = CSS.replace(b"rgba(11, 16, 30, 0.84)", f"rgba(11, 16, 30, {op:.2f})".encode("ascii"))
        css = Gtk.CssProvider()
        css.load_from_data(css_data)
        screen = Gdk.Screen.get_default()
        if screen is not None:
            Gtk.StyleContext.add_provider_for_screen(screen, css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def do_activate(self) -> None:
        if self._win is None:
            self._win = NBarWindow(self)
            self._win.show_all()
        else:
            self._win.present()


def main() -> int:
    GLib.set_prgname(APP_ID)
    GLib.set_application_name("NBar")
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    return int(NBarApp().run(sys.argv))


if __name__ == "__main__":
    raise SystemExit(main())
