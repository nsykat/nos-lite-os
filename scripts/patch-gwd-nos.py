#!/usr/bin/env python3
"""
Patch Compiz 0.8.18 gtk-window-decorator.c for NOS 1.0:
1. Fix meta_get_button_position() under HAVE_MARCO_1_22_2:
   - Remove the broken `if (*x >= 20)` check that broke left-side traffic-light buttons.
   - Subtract fgeom.borders.invisible.left and fgeom.borders.invisible.top (was `+ invisible.top`!).
   - Add _resize_extents.left / _resize_extents.top when NOT maximized, matching
     plugins/decoration.c dw->inputFrame coordinates.
2. Fix update_event_windows():
   - Do not force `y = 0` on button_windows when vertically maximized under Marco themes.
   - Raise mapped button_windows above top-left resize & titlebar move event windows.
3. Fix meta_calc_button_size() to also account for left-side button layouts.
"""
import sys
from pathlib import Path

src_path = Path(sys.argv[1])
text = src_path.read_text(encoding="utf-8")

# 1. Patch meta_get_button_position
old_btn_pos = """    *x = space->clickable.x;
    *y = space->clickable.y;
    *w = space->clickable.width;
    *h = space->clickable.height;
#ifdef HAVE_MARCO_1_22_2
    /*compensate for offset caused by invisible borders
     *taken straight from compiz 0.9
     *but exclude left side buttons so resize border isn't blocked
     */
    if (*x >= 20)
    {
        *x = *x - fgeom.borders.invisible.left;
        *y = *y + fgeom.borders.invisible.top;
    }
#endif
    return TRUE;"""

new_btn_pos = """    *x = space->clickable.x;
    *y = space->clickable.y;
    *w = space->clickable.width;
    *h = space->clickable.height;
#ifdef HAVE_MARCO_1_22_2
    /* space->clickable is in fgeom surface coordinates, which include
     * fgeom.borders.invisible margins that decor_blend_border_picture strips.
     * Meanwhile, dw->inputFrame includes _resize_extents when not maximized.
     */
    *x -= fgeom.borders.invisible.left;
    *y -= fgeom.borders.invisible.top;
    if ((d->state & META_MAXIMIZED) != META_MAXIMIZED)
    {
        *x += _resize_extents.left;
        *y += _resize_extents.top;
    }
#endif
    return TRUE;"""

assert old_btn_pos in text, "Could not find meta_get_button_position target block"
text = text.replace(old_btn_pos, new_btn_pos, 1)

# 2. Patch update_event_windows button mapping
old_upd_btn = """\tif ((*theme_get_button_position) (d, i, width, height, &x, &y, &w, &h))
\t{
\t    if (d->state & WNCK_WINDOW_STATE_MAXIMIZED_VERTICALLY)
\t\ty = 0;
\t    XMapWindow (xdisplay, d->button_windows[i]);
\t    XMoveResizeWindow (xdisplay, d->button_windows[i], x, y, w, h);
\t}"""

new_upd_btn = """\tif ((*theme_get_button_position) (d, i, width, height, &x, &y, &w, &h))
\t{
#ifdef USE_MARCO
\t    if (theme_get_button_position != meta_get_button_position &&
\t\t(d->state & WNCK_WINDOW_STATE_MAXIMIZED_VERTICALLY))
\t\ty = 0;
#else
\t    if (d->state & WNCK_WINDOW_STATE_MAXIMIZED_VERTICALLY)
\t\ty = 0;
#endif
\t    XMapWindow (xdisplay, d->button_windows[i]);
\t    XMoveResizeWindow (xdisplay, d->button_windows[i], x, y, w, h);
\t    XRaiseWindow (xdisplay, d->button_windows[i]);
\t}"""

assert old_upd_btn in text, "Could not find update_event_windows button block"
text = text.replace(old_upd_btn, new_upd_btn, 1)

# 3. Patch meta_calc_button_size to support left-side buttons
old_calc_btn = """    gint i, min_x, x, y, w, h, width;

    width = d->border_layout.top.x2 - d->border_layout.top.x1 -
\td->context->left_space - d->context->right_space;
    min_x = width;

    for (i = 0; i < 3; i++)
    {
\tstatic guint button_actions[3] = {
\t    WNCK_WINDOW_ACTION_CLOSE,
\t    WNCK_WINDOW_ACTION_MAXIMIZE,
\t    WNCK_WINDOW_ACTION_MINIMIZE
\t};

\tif (d->actions & button_actions[i])
\t{
\t    if (meta_get_button_position (d,
\t\t\t\t\t  i,
\t\t\t\t\t  width,
\t\t\t\t\t  256,
\t\t\t\t\t  &x, &y, &w, &h))
\t    {
\t\tif (x > width / 2 && x < min_x)
\t\t    min_x = x;
\t    }
\t}
    }

    d->button_width = width - min_x + 6;"""

new_calc_btn = """    gint i, min_x, max_left_x, x, y, w, h, width;

    width = d->border_layout.top.x2 - d->border_layout.top.x1 -
\td->context->left_space - d->context->right_space;
    min_x = width;
    max_left_x = 0;

    for (i = 0; i < 3; i++)
    {
\tstatic guint button_actions[3] = {
\t    WNCK_WINDOW_ACTION_CLOSE,
\t    WNCK_WINDOW_ACTION_MAXIMIZE,
\t    WNCK_WINDOW_ACTION_MINIMIZE
\t};

\tif (d->actions & button_actions[i])
\t{
\t    if (meta_get_button_position (d,
\t\t\t\t\t  i,
\t\t\t\t\t  width,
\t\t\t\t\t  256,
\t\t\t\t\t  &x, &y, &w, &h))
\t    {
\t\tif (x > width / 2 && x < min_x)
\t\t    min_x = x;
\t\telse if (x <= width / 2 && (x + w) > max_left_x)
\t\t    max_left_x = x + w;
\t    }
\t}
    }

    d->button_width = MAX (width - min_x + 6, max_left_x + 6);"""

assert old_calc_btn in text, "Could not find meta_calc_button_size block"
text = text.replace(old_calc_btn, new_calc_btn, 1)

src_path.write_text(text, encoding="utf-8", newline="\n")
print("[NOS] Successfully patched gtk-window-decorator.c")
