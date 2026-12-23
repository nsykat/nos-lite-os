#!/usr/bin/env python3
"""
Patch Compiz 0.8.18 animation plugin (compiz-plugins-main 0.8.18) for NOS:
1. Authentic macOS Genie Minimize & Unminimize Kinematics (magiclamp.c):
   - Call defaultAnimInit(w) in fxMagicLampInit(w) so storedOpacity and timestep
     are properly initialized on Frame #1.
   - Replace un-eased linear progress with symmetric smooth macOS Genie ease-in-out
     (reversible mid-animation with zero snap).
   - Tune 2-stage funnel formation (preShapePhaseEnd = 0.34, min stretchPhaseEnd = 0.42)
     so tall/maximized windows clearly form the macOS Genie bell funnel while the
     titlebar stays anchored, before gliding smoothly down into the dock icon.
   - Replace harsh slope-10 sigmoid bottleneck with Apple-matched bell S-curve
     (65% slope-5.5 normalized sigmoid + 35% Hermite smoothstep) and clamp fx to [0, 1]
     to prevent negative-fx outward flare when windows overlap the bottom dock.
   - Softly fade the final 10% spout tip as it tucks inside the Plank dock icon.
2. Guaranteed Plank Dock Target (animation.c & magiclamp.c):
   - Never suck minimized windows upward into the 28px top menu bar or top-left
     titlebar mouse pointer when _NET_WM_ICON_GEOMETRY is unset or stale (y < 40).
     Automatically fall back to the bottom Plank dock while preserving Plank's
     exact per-app dock icon coordinates for all tracked windows.
"""
import sys
from pathlib import Path

root = Path(sys.argv[1])
hdr_path = root / "src" / "animation" / "animation-internal.h"
anim_path = root / "src" / "animation" / "animation.c"
lamp_path = root / "src" / "animation" / "magiclamp.c"

# 1. Patch animation-internal.h: declare fxMagicLampUpdateWindowAttrib & nosEnsureDockIcon
hdr_text = hdr_path.read_text(encoding="utf-8")
old_hdr = """Bool
fxMagicLampInit (CompWindow * w);

void
fxMagicLampModelStep (CompWindow * w,
\t\t      float time);"""

new_hdr = """void
nosEnsureDockIcon (CompWindow * w,
\t\t   XRectangle * icon,
\t\t   Bool hasIconGeom);

Bool
fxMagicLampInit (CompWindow * w);

void
fxMagicLampUpdateWindowAttrib (CompWindow * w,
\t\t\t       WindowPaintAttrib * wAttrib);

void
fxMagicLampModelStep (CompWindow * w,
\t\t      float time);"""

assert old_hdr in hdr_text, "Could not find magiclamp prototypes in animation-internal.h"
hdr_text = hdr_text.replace(old_hdr, new_hdr, 1)
hdr_path.write_text(hdr_text, encoding="utf-8", newline="\n")

# 2. Patch animation.c: wire fxMagicLampUpdateWindowAttrib & nosEnsureDockIcon on min/unmin
anim_text = anim_path.read_text(encoding="utf-8")

old_min_icon = """\t\t    if (w->iconGeometrySet)
\t\t    {
\t\t\taw->com.icon = w->iconGeometry;
\t\t    }
\t\t    else
\t\t    {
\t\t\t// Minimize to mouse pointer if there is no
\t\t\t// window list or if the window skips taskbar
\t\t\tif (!getMousePointerXY (w->screen,
\t\t\t\t\t\t&aw->com.icon.x,
\t\t\t\t\t\t&aw->com.icon.y))
\t\t\t{
\t\t\t    // Use screen center if can't get mouse coords
\t\t\t    aw->com.icon.x = w->screen->width / 2;
\t\t\t    aw->com.icon.y = w->screen->height / 2;
\t\t\t}
\t\t\taw->com.icon.width = FAKE_ICON_SIZE;
\t\t\taw->com.icon.height = FAKE_ICON_SIZE;
\t\t    }"""

new_min_icon = """\t\t    if (w->iconGeometrySet)
\t\t\taw->com.icon = w->iconGeometry;
\t\t    nosEnsureDockIcon (w, &aw->com.icon, w->iconGeometrySet);"""

assert old_min_icon in anim_text, "Could not find MINIMIZE iconGeometry block in animation.c"
anim_text = anim_text.replace(old_min_icon, new_min_icon, 1)

old_unmin_icon = """\t\t\tif (w->iconGeometrySet)
\t\t\t{
\t\t\t    aw->com.icon = w->iconGeometry;
\t\t\t}
\t\t\telse
\t\t\t{
\t\t\t    // Unminimize from mouse pointer if there is no
\t\t\t    // window list or if the window skips taskbar
\t\t\t    if (!getMousePointerXY (w->screen,
\t\t\t\t\t\t    &aw->com.icon.x,
\t\t\t\t\t\t    &aw->com.icon.y))
\t\t\t    {
\t\t\t\t// Use screen center if can't get mouse coords
\t\t\t\taw->com.icon.x = w->screen->width / 2;
\t\t\t\taw->com.icon.y = w->screen->height / 2;
\t\t\t    }
\t\t\t    aw->com.icon.width = FAKE_ICON_SIZE;
\t\t\t    aw->com.icon.height = FAKE_ICON_SIZE;
\t\t\t}"""

new_unmin_icon = """\t\t\tif (w->iconGeometrySet)
\t\t\t    aw->com.icon = w->iconGeometry;
\t\t\tnosEnsureDockIcon (w, &aw->com.icon, w->iconGeometrySet);"""

assert old_unmin_icon in anim_text, "Could not find UNMINIMIZE iconGeometry block in animation.c"
anim_text = anim_text.replace(old_unmin_icon, new_unmin_icon, 1)

old_effect_def = """AnimEffect AnimEffectMagicLamp = &(AnimEffectInfo)
    {"animation:Magic Lamp",
     {TRUE, TRUE, TRUE, FALSE, FALSE},
     {.animStepFunc\t\t= fxMagicLampModelStep,
      .initFunc\t\t\t= fxMagicLampInit,
      .initGridFunc\t\t= fxMagicLampInitGrid,
      .updateBBFunc\t\t= modelUpdateBB,
      .useQTexCoord\t\t= TRUE}};"""

new_effect_def = """AnimEffect AnimEffectMagicLamp = &(AnimEffectInfo)
    {"animation:Magic Lamp",
     {TRUE, TRUE, TRUE, FALSE, FALSE},
     {.updateWindowAttribFunc\t= fxMagicLampUpdateWindowAttrib,
      .animStepFunc\t\t= fxMagicLampModelStep,
      .initFunc\t\t\t= fxMagicLampInit,
      .initGridFunc\t\t= fxMagicLampInitGrid,
      .updateBBFunc\t\t= modelUpdateBB,
      .useQTexCoord\t\t= TRUE}};"""

assert old_effect_def in anim_text, "Could not find AnimEffectMagicLamp definition in animation.c"
anim_text = anim_text.replace(old_effect_def, new_effect_def, 1)
anim_path.write_text(anim_text, encoding="utf-8", newline="\n")

# 3. Replace magiclamp.c with authentic macOS Genie implementation
new_magiclamp_c = """/*
 * NOS macOS Genie (Magic Lamp) Engine for Compiz 0.8.18
 * Based on Compiz Animation plugin (C) 2006 Erkin Bahceci (GPLv2+)
 */

#include "animation-internal.h"

void
nosEnsureDockIcon (CompWindow *w,
\t\t   XRectangle *icon,
\t\t   Bool hasIconGeom)
{
    int sw = w->screen->width;
    int sh = w->screen->height;

    /* Reject missing icon geometry or stale top-bar geometry (y < 40 is NOS 28px top menu bar) */
    if (!hasIconGeom || icon->width < 12 || icon->height < 12 ||
\t(icon->y < 40 && icon->height <= 38))
    {
\tint cx = WIN_X (w) + WIN_W (w) / 2 - 22;
\tint minX = sw / 4;
\tint maxX = (sw * 3) / 4 - 44;
\tif (maxX < minX)
\t    cx = sw / 2 - 22;
\telse if (cx < minX)
\t    cx = minX;
\telse if (cx > maxX)
\t    cx = maxX;

\ticon->x = (short) cx;
\ticon->y = (short) (sh - 50);
\ticon->width = 44;
\ticon->height = 44;
\treturn;
    }

    /* Keep Plank's exact dock icon coordinates, ensuring safe width for Q-texcoord quads */
    if (icon->width < 32)
    {
\ticon->x -= (32 - icon->width) / 2;
\ticon->width = 32;
    }
    if (icon->height < 32)
    {
\ticon->y -= (32 - icon->height) / 2;
\ticon->height = 32;
    }
}

static float
fxMagicLampAnimProgress (CompWindow *w)
{
    float p = defaultAnimProgress (w);
    if (p <= 0.0f)
\treturn 0.0f;
    if (p >= 1.0f)
\treturn 1.0f;

    /* Symmetric smooth macOS Genie ease-in-out (C^1 reversible mid-flight) */
    return 0.16f * p + 0.84f * (p * p * (3.0f - 2.0f * p));
}

void
fxMagicLampUpdateWindowAttrib (CompWindow *w,
\t\t\t       WindowPaintAttrib *wAttrib)
{
    ANIM_WINDOW (w);

    if (aw->com.curWindowEvent != WindowEventMinimize &&
\taw->com.curWindowEvent != WindowEventUnminimize)
\treturn;

    float fp = fxMagicLampAnimProgress (w);
    if (fp > 0.90f)
    {
\tfloat t = (fp - 0.90f) / 0.10f;
\tif (t > 1.0f)
\t    t = 1.0f;
\tfloat alpha = 1.0f - 0.88f * (t * t * (3.0f - 2.0f * t));
\tGLushort base = aw->com.storedOpacity ? aw->com.storedOpacity : w->paint.opacity;
\twAttrib->opacity = (GLushort) (base * alpha);
    }
}

void
fxMagicLampInitGrid (CompWindow *w,
\t\t     int *gridWidth, int *gridHeight)
{
    *gridWidth = 2;
    *gridHeight = animGetI (w, ANIM_SCREEN_OPTION_MAGIC_LAMP_GRID_RES);
    if (*gridHeight < 64)
\t*gridHeight = 64;
}

void
fxVacuumInitGrid (CompWindow *w,
\t\t  int *gridWidth, int *gridHeight)
{
    *gridWidth = 2;
    *gridHeight = animGetI (w, ANIM_SCREEN_OPTION_VACUUM_GRID_RES);
}

Bool
fxMagicLampInit (CompWindow *w)
{
    if (!defaultAnimInit (w))
\treturn FALSE;

    ANIM_WINDOW (w);

    XRectangle *icon = &aw->com.icon;
    if (aw->com.curWindowEvent == WindowEventMinimize ||
\taw->com.curWindowEvent == WindowEventUnminimize)
    {
\tnosEnsureDockIcon (w, icon, w->iconGeometrySet);
    }

    int screenHeight = w->screen->height;
    aw->minimizeToTop = (WIN_Y (w) + WIN_H (w) / 2) >
\t(icon->y + icon->height / 2);

    int maxWaves;
    float waveAmpMin, waveAmpMax;
    float distance;

    if (aw->com.curAnimEffect == AnimEffectMagicLamp)
    {
\tmaxWaves = animGetI (w, ANIM_SCREEN_OPTION_MAGIC_LAMP_MAX_WAVES);
\twaveAmpMin =
\t    animGetF (w, ANIM_SCREEN_OPTION_MAGIC_LAMP_WAVE_AMP_MIN);
\twaveAmpMax =
\t    animGetF (w, ANIM_SCREEN_OPTION_MAGIC_LAMP_WAVE_AMP_MAX);
    }
    else
    {
\tmaxWaves = 0;
\twaveAmpMin = 0;
\twaveAmpMax = 0;
    }
    if (waveAmpMax < waveAmpMin)
\twaveAmpMax = waveAmpMin;

    if (maxWaves == 0)
    {
\taw->magicLampWaveCount = 0;
\treturn TRUE;
    }

    if (aw->minimizeToTop)
\tdistance = WIN_Y (w) + WIN_H (w) - icon->y;
    else
\tdistance = icon->y - WIN_Y (w);

    aw->magicLampWaveCount =
\t1 + (float) maxWaves * distance / screenHeight;

    if (!(aw->magicLampWaves))
    {
\taw->magicLampWaves =
\t    calloc (aw->magicLampWaveCount, sizeof (WaveParam));
\tif (!aw->magicLampWaves)
\t{
\t    compLogMessage ("animation", CompLogLevelError,
\t\t\t    "Not enough memory");
\t    return FALSE;
\t}
    }

    int ampDirection = (RAND_FLOAT () < 0.5 ? 1 : -1);
    int i;
    float minHalfWidth = 0.22f;
    float maxHalfWidth = 0.38f;

    for (i = 0; i < aw->magicLampWaveCount; i++)
    {
\taw->magicLampWaves[i].amp =
\t    ampDirection * (waveAmpMax - waveAmpMin) *
\t    rand () / RAND_MAX + ampDirection * waveAmpMin;
\taw->magicLampWaves[i].halfWidth =
\t    RAND_FLOAT () * (maxHalfWidth - minHalfWidth) + minHalfWidth;

\tfloat availPos = 1 - 2 * aw->magicLampWaves[i].halfWidth;
\tfloat posInAvailSegment = 0;

\tif (i > 0)
\t    posInAvailSegment =
\t\t(availPos / aw->magicLampWaveCount) * rand () / RAND_MAX;

\taw->magicLampWaves[i].pos =
\t    (posInAvailSegment +
\t     i * availPos / aw->magicLampWaveCount +
\t     aw->magicLampWaves[i].halfWidth);

\tampDirection *= -1;
    }

    return TRUE;
}

void
fxMagicLampModelStep (CompWindow *w, float time)
{
    defaultAnimStep (w, time);

    ANIM_WINDOW (w);

    Model *model = aw->com.model;
    XRectangle *icon = &aw->com.icon;

    if ((aw->com.curWindowEvent == WindowEventOpen ||
\t aw->com.curWindowEvent == WindowEventClose) &&
\t((aw->com.curAnimEffect == AnimEffectMagicLamp &&
\t  animGetB (w, ANIM_SCREEN_OPTION_MAGIC_LAMP_MOVING_END)) ||
\t (aw->com.curAnimEffect == AnimEffectVacuum &&
\t  animGetB (w, ANIM_SCREEN_OPTION_VACUUM_MOVING_END))))
    {
\tgetMousePointerXY (w->screen, &icon->x, &icon->y);
    }

    float forwardProgress = fxMagicLampAnimProgress (w);

    if (aw->magicLampWaveCount > 0 && !aw->magicLampWaves)
\treturn;

    float iconCloseEndY;
    float iconFarEndY;
    float winFarEndY;
    float winVisibleCloseEndY;

    float winWidthSafe = (w->width > 0) ? (float) w->width : 1.0f;
    float iconShadowLeft =
\t((float) (w->output.left - w->input.left)) *
\ticon->width / winWidthSafe;
    float iconShadowRight =
\t((float) (w->output.right - w->input.right)) *
\ticon->width / winWidthSafe;

    /* Gentle slope-5.5 S-curve endpoints (matches macOS Genie wide mid-screen bell) */
    float s0 = sigmoid2 (0.0f, 2.75f);
    float s1 = sigmoid2 (1.0f, 2.75f);
    float winw = WIN_W (w);
    float winh = WIN_H (w);

    if (aw->minimizeToTop)
    {
\ticonFarEndY = icon->y;
\ticonCloseEndY = icon->y + icon->height;
\twinFarEndY = WIN_Y (w) + winh;
\twinVisibleCloseEndY = WIN_Y (w);
\tif (winVisibleCloseEndY < iconCloseEndY)
\t    winVisibleCloseEndY = iconCloseEndY;
    }
    else
    {
\ticonFarEndY = icon->y + icon->height;
\ticonCloseEndY = icon->y;
\twinFarEndY = WIN_Y (w);
\twinVisibleCloseEndY = WIN_Y (w) + winh;
\tif (winVisibleCloseEndY > iconCloseEndY)
\t    winVisibleCloseEndY = iconCloseEndY;
    }

    /* Phase 1 (0..0.34): form the graceful Genie funnel while top bar stays anchored.
     * Phase 2 (stretchPhaseEnd..1.0): slide the horizontal top bar down through the funnel. */
    float preShapePhaseEnd = 0.34f;
    float preShapeProgress = 0.0f;
    float postStretchProgress = 0.0f;
    float stretchProgress = 0.0f;

    float denom = (iconCloseEndY - winFarEndY) + (iconCloseEndY - winVisibleCloseEndY);
    float ratio = (fabsf (denom) > 1.0f) ?
\t((iconCloseEndY - winVisibleCloseEndY) / denom) : 0.0f;
    if (ratio < 0.0f)
\tratio = 0.0f;
    else if (ratio > 1.0f)
\tratio = 1.0f;

    float stretchPhaseEnd =
\tpreShapePhaseEnd + (1.0f - preShapePhaseEnd) * ratio;
    if (stretchPhaseEnd < preShapePhaseEnd + 0.08f)
\tstretchPhaseEnd = preShapePhaseEnd + 0.08f;

    if (forwardProgress < preShapePhaseEnd)
    {
\tfloat p = forwardProgress / preShapePhaseEnd;
\tpreShapeProgress = p * p * (3.0f - 2.0f * p);
    }

    if (forwardProgress < stretchPhaseEnd)
    {
\tstretchProgress = forwardProgress / stretchPhaseEnd;
    }
    else
    {
\tpostStretchProgress =
\t    (forwardProgress - stretchPhaseEnd) / (1.0f - stretchPhaseEnd);
    }

    float spanY = iconCloseEndY - winFarEndY;
    if (fabsf (spanY) < 1.0f)
\tspanY = (spanY < 0.0f) ? -1.0f : 1.0f;

    Object *object = model->objects;
    int i;
    for (i = 0; i < model->numObjects; i++, object++)
    {
\tfloat origx = w->attrib.x + (winw * object->gridPosition.x -
\t\t\t\t     w->output.left) * model->scale.x;
\tfloat origy = w->attrib.y + (winh * object->gridPosition.y -
\t\t\t\t     w->output.top) * model->scale.y;

\tfloat iconx =
\t    (icon->x - iconShadowLeft) +
\t    (icon->width + iconShadowLeft + iconShadowRight) *
\t    object->gridPosition.x;
\tfloat icony = icon->y + icon->height * object->gridPosition.y;

\tfloat stretchedPos;
\tif (aw->minimizeToTop)
\t    stretchedPos =
\t\tobject->gridPosition.y * origy +
\t\t(1.0f - object->gridPosition.y) * icony;
\telse
\t    stretchedPos =
\t\t(1.0f - object->gridPosition.y) * origy +
\t\tobject->gridPosition.y * icony;

\tif (forwardProgress < stretchPhaseEnd)
\t{
\t    object->position.y =
\t\t(1.0f - stretchProgress) * origy +
\t\tstretchProgress * stretchedPos;
\t}
\telse
\t{
\t    object->position.y =
\t\t(1.0f - postStretchProgress) * stretchedPos +
\t\tpostStretchProgress *
\t\t(stretchedPos + (iconCloseEndY - winFarEndY));
\t}

\t/* Clamp fx to [0, 1] so bottom slices overlapping dock never invert fy < 0 */
\tfloat fx = (iconCloseEndY - object->position.y) / spanY;
\tif (fx < 0.0f)
\t    fx = 0.0f;
\telse if (fx > 1.0f)
\t    fx = 1.0f;

\tfloat sig = (sigmoid2 (fx, 2.75f) - s0) / (s1 - s0);
\tfloat smooth = fx * fx * (3.0f - 2.0f * fx);
\tfloat fy = 0.65f * sig + 0.35f * smooth;
\tfloat targetx = fy * (origx - iconx) + iconx;

\tint wi;
\tfor (wi = 0; wi < aw->magicLampWaveCount; wi++)
\t{
\t    float cosfx = ((fx - aw->magicLampWaves[wi].pos) /
\t\t\t   aw->magicLampWaves[wi].halfWidth);
\t    if (cosfx < -1.0f || cosfx > 1.0f)
\t\tcontinue;
\t    targetx +=
\t\taw->magicLampWaves[wi].amp * model->scale.x *
\t\t(cos (cosfx * M_PI) + 1.0f) / 2.0f;
\t}

\tif (forwardProgress < preShapePhaseEnd)
\t    object->position.x =
\t\t(1.0f - preShapeProgress) * origx + preShapeProgress * targetx;
\telse
\t    object->position.x = targetx;

\tif (aw->minimizeToTop)
\t{
\t    if (object->position.y < iconFarEndY)
\t\tobject->position.y = iconFarEndY;
\t}
\telse
\t{
\t    if (object->position.y > iconFarEndY)
\t\tobject->position.y = iconFarEndY;
\t}
    }
}
"""

lamp_path.write_text(new_magiclamp_c, encoding="utf-8", newline="\n")
print("[NOS] Successfully patched Compiz 0.8.18 libanimation (macOS Genie S-curve + Plank dock target)")
