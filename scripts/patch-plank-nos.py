#!/usr/bin/env python3
"""
Patch Plank 0.11.89 lib/Items/FileDockItem.vala for NOS:
1. Empty pinned folders (e.g. Documents) render their crisp full-color macOS
   folder icon directly on the dock instead of Plank's blank black square.
2. Non-empty pinned folders (e.g. sf_GDRIVE) render on a sleek macOS Sonoma
   frosted dark-glass squircle tile (instead of harsh opaque black + white border).
3. Load 2x2 preview icons at 48px before downscaling with Cairo/GdkPixbuf so
   WhiteSur-dark serves full-color glossy blue folders & rich file icons instead
   of 16px monochrome white wireframe outlines.
"""
import sys
from pathlib import Path

vala_path = Path(sys.argv[1])
text = vala_path.read_text(encoding="utf-8")

old_block = """\t\t/**
\t\t * {@inheritDoc}
\t\t */
\t\tprotected override void draw_icon_fast (Surface surface)
\t\t{
\t\t\tunowned Cairo.Context cr = surface.Context;
\t\t\tvar width = surface.Width;
\t\t\tvar height = surface.Height;
\t\t\tvar radius = 3 + 6 * height / (128 - 48);
\t\t\tdouble x_scale = 1.0, y_scale = 1.0;
\t\t\tsurface.Internal.get_device_scale (out x_scale, out y_scale);
\t\t\tvar line_width_half = 0.5 * (int) double.max (x_scale, y_scale);
\t\t\t
\t\t\tcr.move_to (radius, line_width_half);
\t\t\tcr.arc (width - radius - line_width_half, radius + line_width_half, radius, -Math.PI_2, 0);
\t\t\tcr.arc (width - radius - line_width_half, height - radius - line_width_half, radius, 0, Math.PI_2);
\t\t\tcr.arc (radius + line_width_half, height - radius - line_width_half, radius, Math.PI_2, Math.PI);
\t\t\tcr.arc (radius + line_width_half, radius + line_width_half, radius, Math.PI, -Math.PI_2);
\t\t\tcr.close_path ();
\t\t\t
\t\t\tcr.set_source_rgba (1, 1, 1, 0.6);
\t\t\tcr.set_line_width (2 * line_width_half);
\t\t\tcr.stroke_preserve ();
\t\t\t
\t\t\tvar rg = new Cairo.Pattern.radial (width / 2, height, height / 8, width / 2, height, height);
\t\t\trg.add_color_stop_rgba (0, 0, 0, 0, 1);
\t\t\trg.add_color_stop_rgba (1, 0, 0, 0, 0.6);
\t\t\t
\t\t\tcr.set_source (rg);
\t\t\tcr.fill ();
\t\t}
\t\t
\t\t/**
\t\t * {@inheritDoc}
\t\t */
\t\tprotected override void draw_icon (Surface surface)
\t\t{
\t\t\tif (!is_valid () || !has_default_icon_match ()) {
\t\t\t\tbase.draw_icon (surface);
\t\t\t\treturn;
\t\t\t}
\t\t\t
\t\t\tunowned Cairo.Context cr = surface.Context;
\t\t\tvar width = surface.Width;
\t\t\tvar height = surface.Height;
\t\t\tvar radius = 3 + 6 * height / (128 - 48);
\t\t\t
\t\t\tdraw_icon_fast (surface);
\t\t\t
\t\t\tvar icons = new Gee.HashMap<string, string> ();
\t\t\tvar keys = new Gee.ArrayList<string> ();
\t\t\t
\t\t\tget_files (OwnedFile).map_iterator ().foreach ((display_name, file) => {
\t\t\t\tstring icon, text;
\t\t\t\tvar uri = file.get_uri ();
\t\t\t\tif (uri.has_suffix (".desktop")) {
\t\t\t\t\tApplicationDockItem.parse_launcher (uri, out icon, out text);
\t\t\t\t} else {
\t\t\t\t\ticon = DrawingService.get_icon_from_file (file) ?? "";
\t\t\t\t\ttext = display_name ?? "";
\t\t\t\t}
\t\t\t\t
\t\t\t\tvar key = "%s%s".printf (text, uri);
\t\t\t\ticons.set (key, icon);
\t\t\t\tkeys.add (key);

\t\t\t\treturn true;
\t\t\t});
\t\t\t
\t\t\tvar pos = 0;
\t\t\tvar icon_width = (int) ((width - 80 * radius / 33.0) / 2.0);
\t\t\tvar icon_height = (int) ((height - 80 * radius / 33.0) / 2.0);
\t\t\tvar offset = (int) ((width - 2 * icon_width) / 3.0);
\t\t\t
\t\t\tkeys.sort ();
\t\t\tforeach (var s in keys) {
\t\t\t\tvar x = pos % 2;
\t\t\t\tint y = pos / 2;
\t\t\t\t
\t\t\t\tif (++pos > 4)
\t\t\t\t\tbreak;
\t\t\t\t
\t\t\t\tvar pbuf = DrawingService.load_icon (icons.get (s), icon_width, icon_height);
\t\t\t\tGdk.cairo_set_source_pixbuf (cr, pbuf,
\t\t\t\t\tx * (icon_width + offset) + offset + (icon_width - pbuf.width) / 2,
\t\t\t\t\ty * (icon_height + offset) + offset + (icon_height - pbuf.height) / 2);
\t\t\t\tcr.paint ();
\t\t\t}
\t\t}"""

new_block = """\t\tstring get_nos_folder_icon ()
\t\t{
\t\t\tvar bname = (OwnedFile.get_basename () ?? "").down ();
\t\t\tvar path = OwnedFile.get_path () ?? "";
\t\t\tif (path != "" && path == Environment.get_home_dir ())
\t\t\t\treturn "user-home;;folder-home;;folder;;inode-directory";
\t\t\tif (bname == "documents")
\t\t\t\treturn "folder-documents;;folder;;inode-directory";
\t\t\tif (bname == "downloads")
\t\t\t\treturn "folder-download;;folder-downloads;;folder;;inode-directory";
\t\t\tif (bname == "pictures" || bname == "photos" || bname == "screenshot" || bname == "screenshots")
\t\t\t\treturn "folder-pictures;;folder;;inode-directory";
\t\t\tif (bname == "videos" || bname == "movies")
\t\t\t\treturn "folder-videos;;folder;;inode-directory";
\t\t\tif (bname == "music" || bname == "audio")
\t\t\t\treturn "folder-music;;folder;;inode-directory";
\t\t\tif (bname == "desktop")
\t\t\t\treturn "user-desktop;;folder-desktop;;folder;;inode-directory";
\t\t\tvar raw = Icon.replace ("-symbolic", "");
\t\t\tif (raw != "" && raw != DEFAULT_ICONS)
\t\t\t\treturn raw + ";;folder;;inode-directory";
\t\t\treturn "folder;;inode-directory";
\t\t}
\t\t
\t\tstatic Gdk.Pixbuf scale_pixbuf_fit (Gdk.Pixbuf src, int max_w, int max_h)
\t\t{
\t\t\tif (src.width <= 0 || src.height <= 0 || max_w <= 0 || max_h <= 0)
\t\t\t\treturn src;
\t\t\tdouble scale = double.min ((double) max_w / src.width, (double) max_h / src.height);
\t\t\tint tw = int.max (1, (int) Math.round (src.width * scale));
\t\t\tint th = int.max (1, (int) Math.round (src.height * scale));
\t\t\tif (tw == src.width && th == src.height)
\t\t\t\treturn src;
\t\t\treturn src.scale_simple (tw, th, Gdk.InterpType.BILINEAR) ?? src;
\t\t}
\t\t
\t\t/**
\t\t * {@inheritDoc}
\t\t */
\t\tprotected override void draw_icon_fast (Surface surface)
\t\t{
\t\t\tunowned Cairo.Context cr = surface.Context;
\t\t\tdouble width = surface.Width;
\t\t\tdouble height = surface.Height;
\t\t\tdouble pad = double.max (1.5, width * 0.04);
\t\t\tdouble x = pad;
\t\t\tdouble y = pad;
\t\t\tdouble w = width - 2.0 * pad;
\t\t\tdouble h = height - 2.0 * pad;
\t\t\tdouble radius = double.min (w, h) * 0.22;
\t\t\tdouble x_scale = 1.0, y_scale = 1.0;
\t\t\tsurface.Internal.get_device_scale (out x_scale, out y_scale);
\t\t\tdouble lw = 1.0 * double.max (1.0, double.max (x_scale, y_scale) * 0.5);
\t\t\t
\t\t\tcr.new_path ();
\t\t\tcr.arc (x + w - radius, y + radius, radius, -Math.PI_2, 0);
\t\t\tcr.arc (x + w - radius, y + h - radius, radius, 0, Math.PI_2);
\t\t\tcr.arc (x + radius, y + h - radius, radius, Math.PI_2, Math.PI);
\t\t\tcr.arc (x + radius, y + radius, radius, Math.PI, -Math.PI_2);
\t\t\tcr.close_path ();
\t\t\t
\t\t\tvar lg = new Cairo.Pattern.linear (0, y, 0, y + h);
\t\t\tlg.add_color_stop_rgba (0.0, 0.16, 0.23, 0.36, 0.72);
\t\t\tlg.add_color_stop_rgba (1.0, 0.07, 0.10, 0.18, 0.86);
\t\t\tcr.set_source (lg);
\t\t\tcr.fill_preserve ();
\t\t\t
\t\t\tcr.set_source_rgba (0.74, 0.88, 1.0, 0.38);
\t\t\tcr.set_line_width (lw);
\t\t\tcr.stroke ();
\t\t}
\t\t
\t\t/**
\t\t * {@inheritDoc}
\t\t */
\t\tprotected override void draw_icon (Surface surface)
\t\t{
\t\t\tif (!is_valid () || !has_default_icon_match ()) {
\t\t\t\tbase.draw_icon (surface);
\t\t\t\treturn;
\t\t\t}
\t\t\t
\t\t\tunowned Cairo.Context cr = surface.Context;
\t\t\tvar width = surface.Width;
\t\t\tvar height = surface.Height;
\t\t\t
\t\t\tvar icons = new Gee.HashMap<string, string> ();
\t\t\tvar keys = new Gee.ArrayList<string> ();
\t\t\t
\t\t\tget_files (OwnedFile).map_iterator ().foreach ((display_name, file) => {
\t\t\t\tstring icon, text;
\t\t\t\tvar uri = file.get_uri ();
\t\t\t\tif (uri.has_suffix (".desktop")) {
\t\t\t\t\tApplicationDockItem.parse_launcher (uri, out icon, out text);
\t\t\t\t} else {
\t\t\t\t\ticon = DrawingService.get_icon_from_file (file) ?? "";
\t\t\t\t\ttext = display_name ?? "";
\t\t\t\t}
\t\t\t\ticon = icon.replace ("-symbolic", "");
\t\t\t\t
\t\t\t\tvar key = "%s%s".printf (text, uri);
\t\t\t\ticons.set (key, icon);
\t\t\t\tkeys.add (key);

\t\t\t\treturn true;
\t\t\t});
\t\t\t
\t\t\t// Empty folder (e.g. Documents): render crisp full-color macOS folder icon with no box
\t\t\tif (keys.size == 0) {
\t\t\t\tint target_w = int.max (1, (int) Math.round (width * 0.90));
\t\t\t\tint target_h = int.max (1, (int) Math.round (height * 0.90));
\t\t\t\tint hi = int.max (48, int.max (target_w, target_h));
\t\t\t\tvar raw_pb = DrawingService.load_icon (get_nos_folder_icon (), hi, hi);
\t\t\t\tvar pbuf = scale_pixbuf_fit (raw_pb, target_w, target_h);
\t\t\t\tGdk.cairo_set_source_pixbuf (cr, pbuf,
\t\t\t\t\t(width - pbuf.width) / 2.0,
\t\t\t\t\t(height - pbuf.height) / 2.0);
\t\t\t\tcr.paint ();
\t\t\t\treturn;
\t\t\t}
\t\t\t
\t\t\t// Non-empty folder stack: frosted dark-glass squircle with full-color 48px-sampled 2x2 grid
\t\t\tdraw_icon_fast (surface);
\t\t\t
\t\t\tdouble pad = double.max (1.5, width * 0.04);
\t\t\tdouble inner_pad = double.max (4.0, width * 0.12);
\t\t\tdouble gap = double.max (2.0, width * 0.06);
\t\t\tint cell_w = int.max (1, (int) Math.floor ((width - 2.0 * (pad + inner_pad) - gap) / 2.0));
\t\t\tint cell_h = int.max (1, (int) Math.floor ((height - 2.0 * (pad + inner_pad) - gap) / 2.0));
\t\t\tdouble start_x = (width - (2.0 * cell_w + gap)) / 2.0;
\t\t\tdouble start_y = (height - (2.0 * cell_h + gap)) / 2.0;
\t\t\tint hi_cell = int.max (48, int.max (cell_w, cell_h));
\t\t\t
\t\t\tvar pos = 0;
\t\t\tkeys.sort ();
\t\t\tforeach (var s in keys) {
\t\t\t\tvar col = pos % 2;
\t\t\t\tint row = pos / 2;
\t\t\t\t
\t\t\t\tif (++pos > 4)
\t\t\t\t\tbreak;
\t\t\t\t
\t\t\t\tvar raw_pb = DrawingService.load_icon (icons.get (s), hi_cell, hi_cell);
\t\t\t\tvar pbuf = scale_pixbuf_fit (raw_pb, cell_w, cell_h);
\t\t\t\tdouble dx = start_x + col * (cell_w + gap) + (cell_w - pbuf.width) / 2.0;
\t\t\t\tdouble dy = start_y + row * (cell_h + gap) + (cell_h - pbuf.height) / 2.0;
\t\t\t\tGdk.cairo_set_source_pixbuf (cr, pbuf, dx, dy);
\t\t\t\tcr.paint ();
\t\t\t}
\t\t}"""

assert old_block in text, "Could not find draw_icon_fast/draw_icon target block in FileDockItem.vala"
text = text.replace(old_block, new_block, 1)
vala_path.write_text(text, encoding="utf-8", newline="\n")
print("[NOS] Successfully patched Plank 0.11.89 FileDockItem.vala (macOS folder icon & frosted glass stack)")
