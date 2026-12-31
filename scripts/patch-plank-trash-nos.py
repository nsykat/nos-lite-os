#!/usr/bin/env python3
"""
Patch Plank 0.11.89 docklets/Trash/TrashDockItem.vala for NOS:
Fixes the oversized/clipped 'Restore Files' menu header in GTK 3 dark themes
by replacing any Pango markup/scale header with a clean normal-sized muted label.
"""
import re
import sys
from pathlib import Path

vala_path = Path(sys.argv[1])
text = vala_path.read_text(encoding="utf-8")

# Print matching context for CI visibility
for i, line in enumerate(text.splitlines(), 1):
    if any(k in line for k in ("Restore Files", "create_literal_menu_item", "markup", "Scale", "Pango")):
        print(f"[trash-patch] {i}: {line}")

orig = text

# 0. Replace Plank's buggy TitledSeparatorMenuItem.no_line (_("Restore Files"))
#    which draws oversized clipped text under GTK 3.24 + WhiteSur-Dark
text = re.sub(
    r'items\.add\s*\(\s*new\s+TitledSeparatorMenuItem\.no_line\s*\(\s*_\(\s*"Restore Files"\s*\)\s*\)\s*\)\s*;',
    '{ var _nos_rf_hdr = new Gtk.MenuItem.with_label (_("Restore Files")); _nos_rf_hdr.sensitive = false; items.add (_nos_rf_hdr); }',
    text,
)

# 1. Replace oversized Pango markup around Restore Files if present
text = re.sub(
    r'set_markup\s*\(\s*"[^"]*Restore Files[^"]*"\s*\)',
    'set_text (_("Restore Files"))',
    text,
)

# 2. Replace any Pango.Scale.LARGE / X_LARGE / XX_LARGE attribute scaling on menu header
text = re.sub(r'Pango\.Scale\.(?:X_|XX_)?LARGE', '1.0', text)

# 3. Replace '<b>%s</b>'.printf (_("Restore Files")) or similar
text = re.sub(
    r'<b>\s*%\s*s\s*</b>\.printf\s*\(\s*_\(\s*"Restore Files"\s*\)\s*\)',
    '_("Restore Files")',
    text,
)

# 4. Also check for large/x-large/xx-large span tags anywhere in TrashDockItem.vala
text = re.sub(r"size=['\"](?:large|x-large|xx-large)['\"]", "size='medium'", text)

if text != orig:
    vala_path.write_text(text, encoding="utf-8")
    print("[trash-patch] Successfully patched TrashDockItem.vala")
else:
    print("[trash-patch] No oversized Restore Files pattern matched — inspect log lines above")
