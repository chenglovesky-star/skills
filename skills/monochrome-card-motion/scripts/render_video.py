#!/usr/bin/env python3
"""Render the card-grid style to a short MP4 preview using Pillow and ffmpeg.

This is a lightweight preview renderer. The SVG/HTML generator remains the
source of truth for editable artwork, while this script rasterizes the same
visual grammar into a loopable video file.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from build_grid import DEFAULT_ICONS, PALETTE, card_data, split_label


# CJK-capable fonts, tried in order: macOS first, then Linux. Each entry is
# (path, collection index). Index 2 of Noto Sans CJK is the Simplified Chinese face.
CJK_FONT_CANDIDATES: list[tuple[str, int]] = [
    ("/System/Library/Fonts/PingFang.ttc", 0),
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
    ("/System/Library/Fonts/STHeiti Medium.ttc", 0),
    ("/System/Library/Fonts/STHeiti Light.ttc", 0),
    ("/Library/Fonts/Arial Unicode.ttf", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 2),
    ("/usr/share/fonts/opentype/noto/NotoSansCJKsc-Regular.otf", 0),
    ("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc", 2),
    ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 0),
    ("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc", 0),
    ("/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf", 0),
    ("/usr/share/fonts/truetype/droid/DroidSansFallback.ttf", 0),
]
_CJK_CHARS = re.compile(r"[\u2e80-\u9fff\uac00-\ud7af\uf900-\ufaff\uff00-\uffef\u3000-\u303f]")
_cjk_font_cache: dict[int, Any] = {}
_cjk_warned = False


def font(path: str | None, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [path] if path else []
    candidates += [
        "/System/Library/Fonts/SFNS.ttf",
        "/System/Library/Fonts/SFCompact.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        if candidate:
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                pass
    return ImageFont.load_default()


def _fc_cjk_candidates() -> list[tuple[str, int]]:
    """Ask fontconfig for any installed Chinese-capable font as a last resort."""
    try:
        out = subprocess.run(["fc-list", "-f", "%{file}\n", ":lang=zh"], capture_output=True, text=True, check=False).stdout
    except OSError:
        return []
    return [(line.strip(), 0) for line in out.splitlines() if line.strip()]


def _covers_cjk(fnt: ImageFont.FreeTypeFont) -> bool:
    """True when the font has a real glyph for a common Han character.

    Missing glyphs fall back to .notdef, so compare the Han glyph bitmap with
    the bitmap of an unassigned code point (U+0378), which is .notdef.
    """
    try:
        han = fnt.getmask("\u6e32")
        notdef = fnt.getmask("\u0378")
        if han.getbbox() is None:
            return False
        return not (han.size == notdef.size and bytes(han) == bytes(notdef))
    except Exception:
        return True


def cjk_font(size: int) -> ImageFont.FreeTypeFont | None:
    global _cjk_warned
    if size in _cjk_font_cache:
        return _cjk_font_cache[size]
    for candidate, index in CJK_FONT_CANDIDATES + _fc_cjk_candidates():
        try:
            fnt = ImageFont.truetype(candidate, size, index=index)
        except OSError:
            continue
        if _covers_cjk(fnt):
            _cjk_font_cache[size] = fnt
            return fnt
    if not _cjk_warned:
        print("Warning: no CJK font found; Chinese text may render as boxes. Install fonts-noto-cjk.", file=__import__("sys").stderr)
        _cjk_warned = True
    _cjk_font_cache[size] = None
    return None


def text_font(text: str, base: ImageFont.ImageFont) -> ImageFont.ImageFont:
    """Use a CJK font for strings containing Chinese/Japanese/Korean characters."""
    if not _CJK_CHARS.search(text):
        return base
    size = getattr(base, "size", 12)
    return cjk_font(int(size)) or base


def xy(draw: ImageDraw.ImageDraw, text: str, center: tuple[float, float], fnt: ImageFont.ImageFont, fill: str) -> None:
    fnt = text_font(text, fnt)
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((center[0] - (box[2]-box[0])/2, center[1] - (box[3]-box[1])/2 - box[1]), text, font=fnt, fill=fill)


def line(draw: ImageDraw.ImageDraw, points: list[tuple[float, float]], fill: str, width: int) -> None:
    draw.line(points, fill=fill, width=max(1, width), joint="curve")


def ellipse(draw: ImageDraw.ImageDraw, box: tuple[float, float, float, float], outline: str | None = None, width: int = 2, fill: str | None = None) -> None:
    draw.ellipse(tuple(round(v) for v in box), outline=outline, width=max(1, width), fill=fill)


def draw_icon(draw: ImageDraw.ImageDraw, canvas: Image.Image, kind: str, cx: float, cy: float, size: float, fg: str, accent: str, phase: float, stroke: int) -> None:
    r = size * .38
    sw = max(2, stroke)
    # The icon positions mirror the SVG grammar and only add a restrained phase wobble.
    cx += math.sin(phase * 2 * math.pi) * size * .008
    cy += math.cos(phase * 2 * math.pi) * size * .008
    if kind == "stripes":
        ellipse(draw, (cx-r, cy-r, cx+r, cy+r), outline=fg, width=sw)
        # clip-like masking by drawing into an offscreen transparent layer
        layer = canvas.copy()
        ld = ImageDraw.Draw(layer)
        for i in range(-3, 4):
            x = cx + i * size * .12
            line(ld, [(x-size*.16, cy+r*1.2), (x+size*.27, cy-r*1.2)], fg, sw)
        mask = Image.new("L", canvas.size, 0)
        md = ImageDraw.Draw(mask)
        md.ellipse((cx-r, cy-r, cx+r, cy+r), fill=255)
        canvas.paste(layer, (0, 0), mask)
        ellipse(draw, (cx-r, cy-r, cx+r, cy+r), outline=fg, width=sw)
    elif kind == "globe":
        ellipse(draw, (cx-r, cy-r, cx+r, cy+r), outline=fg, width=sw)
        line(draw, [(cx-r,cy),(cx+r,cy)], fg, sw)
        draw.arc((cx-r*.5, cy-r, cx+r*.5, cy+r), 90, 270, fill=fg, width=sw)
        draw.arc((cx-r*.5, cy-r, cx+r*.5, cy+r), 270, 90, fill=fg, width=sw)
        draw.arc((cx-r*.62, cy-r*.52, cx+r*.62, cy+r*.52), 180, 360, fill=fg, width=sw)
        draw.arc((cx-r*.62, cy-r*.52, cx+r*.62, cy+r*.52), 0, 180, fill=fg, width=sw)
        line(draw, [(cx-size*.14,cy+size*.08),(cx-size*.06,cy-size*.02),(cx+size*.02,cy+size*.08),(cx+size*.1,cy-size*.02)], fg, sw)
    elif kind in {"face", "ring", "egg", "orb"}:
        filled = kind in {"face", "egg"}
        ellipse(draw, (cx-r,cy-r,cx+r,cy+r), outline=fg if kind != "orb" else accent, width=sw, fill=fg if filled else None)
        eye = "#f4f3ee" if filled else fg
        draw.arc((cx-size*.16,cy-size*.04,cx-size*.02,cy+size*.12), 190, 350, fill=eye, width=sw)
        draw.arc((cx+size*.00,cy-size*.04,cx+size*.14,cy+size*.12), 190, 350, fill=eye, width=sw)
        if kind == "egg": line(draw, [(cx-r*.5,cy+r*.28),(cx-r*.75,cy+r*.55)], eye, sw)
    elif kind == "bars":
        base=cy+size*.25
        for i,h in enumerate([.28,.5,.38,.72,.46]):
            x=cx-size*.3+i*size*.15
            line(draw,[(x,base),(x,base-size*h)],fg,sw)
        line(draw,[(cx-size*.36,base),(cx+size*.37,base)],fg,sw)
    elif kind == "dots":
        for yy in range(-2,3):
            for xx in range(-2,3):
                if (xx+yy) % 3 != 0:
                    ellipse(draw,(cx+xx*size*.12-size*.028,cy+yy*size*.12-size*.028,cx+xx*size*.12+size*.028,cy+yy*size*.12+size*.028),fill=fg)
        line(draw,[(cx-size*.08,cy+size*.16),(cx-size*.02,cy-size*.12)],fg,sw)
        line(draw,[(cx+size*.08,cy+size*.16),(cx+size*.14,cy-size*.12)],fg,sw)
    elif kind == "pie":
        ellipse(draw,(cx-r,cy-r,cx+r,cy+r),outline=fg,width=sw)
        draw.pieslice((cx-r,cy-r,cx+r,cy+r),270,360,fill=fg,outline=fg)
        line(draw,[(cx,cy),(cx-size*.08,cy-size*.2)],accent,sw)
    elif kind in {"grid", "checker", "mesh"}:
        n=5 if kind != "mesh" else 4
        step=size*.12
        start=cx-step*(n-1)/2
        for i in range(n):
            for j in range(n):
                x=start+i*step-step*.42; y=cy-size*.25+j*step-step*.42
                fill=fg if kind=="checker" and (i+j)%2==0 else None
                draw.rectangle((x,y,x+step*.84,y+step*.84),outline=fg,width=max(1,sw//2),fill=fill)
    elif kind == "loose":
        ellipse(draw,(cx-size*.34,cy-size*.19,cx-size*.0,cy+size*.19),outline=fg,width=sw)
        pts=[]
        for i in range(41):
            t=i/40
            x=cx-size*.02+t*size*.5
            y=cy+math.sin(t*math.pi*2.1)*size*.22
            pts.append((x,y))
        line(draw,pts,fg,sw)
        line(draw,[(cx+size*.25,cy-size*.28),(cx+size*.48,cy-size*.28)],fg,sw)
    elif kind == "plug":
        draw.rounded_rectangle((cx-size*.22,cy-size*.12,cx+size*.12,cy+size*.12),radius=max(2,int(size*.04)),fill=fg)
        line(draw,[(cx-size*.02,cy-size*.04),(cx+size*.35,cy-size*.04)],fg,max(sw,3))
        line(draw,[(cx+size*.1,cy-size*.22),(cx+size*.1,cy-size*.4)],fg,sw)
        line(draw,[(cx+size*.22,cy-size*.22),(cx+size*.22,cy-size*.4)],fg,sw)
        ellipse(draw,(cx+size*.4,cy+size*.12,cx+size*.56,cy+size*.28),outline=fg,width=max(1,sw//2))
    elif kind == "checklist":
        for i in range(3):
            yy=cy-size*.2+i*size*.16
            ellipse(draw,(cx-size*.315,yy-size*.035,cx-size*.245,yy+size*.035),fill=fg)
            line(draw,[(cx-size*.14,yy),(cx+size*.32,yy)],fg,sw)
    elif kind == "meter":
        draw.arc((cx-r,cy-r*.55,cx+r,cy+r*1.25),180,360,fill=fg,width=sw)
        line(draw,[(cx,cy+size*.17),(cx+size*.2,cy-size*.12)],fg,sw)
        ellipse(draw,(cx-size*.04,cy+size*.13,cx+size*.04,cy+size*.21),fill=fg)
    elif kind == "split":
        ellipse(draw,(cx-size*.56,cy-r,cx+size*.2,cy+r),outline=fg,width=sw)
        ellipse(draw,(cx-size*.2,cy-r,cx+size*.56,cy+r),outline=fg,width=sw)
        line(draw,[(cx,cy-r),(cx,cy+r)],fg,sw)
    elif kind == "sun":
        ellipse(draw,(cx-r*.62,cy-r*.62,cx+r*.62,cy+r*.62),outline=fg,width=sw)
        for i in range(8):
            a=math.pi*2*i/8
            line(draw,[(cx+math.cos(a)*r*.78,cy+math.sin(a)*r*.78),(cx+math.cos(a)*r,cy+math.sin(a)*r)],fg,sw)
    elif kind == "droplet":
        pts=[]
        for i in range(41):
            t=math.pi*2*i/40
            # teardrop outline in parametric form
            x=cx+math.sin(t)*r*.75
            y=cy-r*.15-math.cos(t)*r*.95
            pts.append((x,y))
        line(draw,pts,fg,sw)
    elif kind == "tree":
        line(draw,[(cx,cy-size*.25),(cx,cy+size*.27)],fg,sw)
        for dx in [-.25,0,.25]:
            ellipse(draw,(cx+size*dx-size*.08,cy-size*.4+abs(dx)*size*.12-size*.08,cx+size*dx+size*.08,cy-size*.4+abs(dx)*size*.12+size*.08),fill=fg)
    elif kind == "wave":
        pts=[(cx-r+2*r*i/40,cy+math.sin(i/40*math.pi*2.8)*size*.14) for i in range(41)]
        line(draw,pts,fg,sw)
        line(draw,[(cx-r,cy+size*.18),(cx+r,cy+size*.18)],fg,max(1,sw//2))
    elif kind == "crew":
        for i in range(3):
            px=cx-size*.25+i*size*.25
            ellipse(draw,(px-size*.1,cy-size*.15,px+size*.1,cy+size*.05),fill=fg)
            draw.arc((px-size*.13,cy+size*.03,px+size*.13,cy+size*.28),180,360,fill=fg,width=sw)
    else:
        ellipse(draw,(cx-r,cy-r,cx+r,cy+r),outline=fg,width=sw)


ICON_EXTENT = 0.50  # farthest icon stroke from the icon centre, in units of icon size
ICON_HALF_W = 0.58  # farthest horizontal extent (split / plug icons)


def _text_width(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.ImageFont) -> float:
    fnt = text_font(text, fnt)
    return float(draw.textlength(text, font=fnt))


def _text_height(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.ImageFont) -> tuple[float, float]:
    """Return (top, bottom) offsets of the drawn glyphs relative to the text origin."""
    fnt = text_font(text, fnt)
    box = draw.textbbox((0, 0), text or "Ag", font=fnt)
    return float(box[1]), float(box[3])


def fit_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.ImageFont, max_w: float) -> str:
    """Truncate text by measured pixel width, adding an ellipsis when it does not fit."""
    text = " ".join(str(text).split())
    if _text_width(draw, text, fnt) <= max_w:
        return text
    base = text.rstrip("\u2026. ")
    while base and _text_width(draw, base + "\u2026", fnt) > max_w:
        base = base[:-1].rstrip()
    return (base + "\u2026") if base else ""


def fit_label_lines(draw: ImageDraw.ImageDraw, label: str, fnt: ImageFont.ImageFont, max_w: float) -> list[str]:
    """Fit a card label into at most two lines, each within max_w pixels."""
    label = " ".join(str(label).split())
    if _text_width(draw, label, fnt) <= max_w:
        return [label]
    words = label.split(" ")
    if len(words) >= 2:
        best: tuple[float, list[str]] | None = None
        for k in range(1, len(words)):
            a, b = " ".join(words[:k]), " ".join(words[k:])
            wa, wb = _text_width(draw, a, fnt), _text_width(draw, b, fnt)
            if wa <= max_w and wb <= max_w:
                score = abs(wa - wb)
                if best is None or score < best[0]:
                    best = (score, [a, b])
        if best:
            return best[1]
        # Too long even on two lines: keep the first line full, ellipsize the rest.
        first = words[0]
        rest_start = 1
        while rest_start < len(words) and _text_width(draw, first + " " + words[rest_start], fnt) <= max_w:
            first = first + " " + words[rest_start]
            rest_start += 1
        if rest_start < len(words):
            return [fit_text(draw, first, fnt, max_w), fit_text(draw, " ".join(words[rest_start:]), fnt, max_w)]
    # Single long token (path, hash, CJK run): split by characters across two lines.
    chars = list(label)
    cut = len(chars)
    while cut > 1 and _text_width(draw, "".join(chars[:cut]), fnt) > max_w:
        cut -= 1
    first = "".join(chars[:cut])
    rest = "".join(chars[cut:])
    return [first, fit_text(draw, rest, fnt, max_w)] if rest else [first]


def draw_centered(draw: ImageDraw.ImageDraw, text: str, cx: float, cy: float, fnt: ImageFont.ImageFont, fill: str) -> None:
    """Draw text centred horizontally and vertically on (cx, cy) using its glyph box."""
    fnt = text_font(text, fnt)
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((cx - (box[2] - box[0]) / 2 - box[0], cy - (box[3] - box[1]) / 2 - box[1]), text, font=fnt, fill=fill)


def render_frame(config: dict[str, Any], width: int, height: int, t: float) -> Image.Image:
    cols = int(config.get("cols", 5)); rows = int(config.get("rows", 6))
    gap = float(config.get("gap", 18)); margin_x = float(config.get("margin_x", 28))
    radius = float(config.get("radius", 26)); seed = int(config.get("seed", 21))
    chrome = bool(config.get("chrome", False))
    palette = {**PALETTE, **config.get("palette", {})}
    sx = width / 1080; sy = height / 1440
    unit = min(sx, sy)
    sx0 = margin_x * sx
    gapx = gap * sx
    gapy = gap * sy

    cards = card_data(config)
    total = cols * rows
    if len(cards) < total:
        cards += [{"label": f"Card {i+1}", "icon": DEFAULT_ICONS[i % len(DEFAULT_ICONS)]} for i in range(len(cards), total)]
    cards = cards[:total]
    dark_indices = set(int(i) for i in config.get("dark_indices", [2, 4, 13, 15, 22, 27]))

    image = Image.new("RGB", (width, height), palette["canvas"])
    draw = ImageDraw.Draw(image)

    # ---- Vertical bands: header | grid | footer, never overlapping. ----
    title_font = font(None, max(10, round(34 * unit)))
    header_meta_font = font("/System/Library/Fonts/SFNSMono.ttf", max(7, round(12 * unit)))
    if chrome:
        t_top, t_bot = _text_height(draw, "SELF-IMPROVING GRID", title_font)
        title_y = round(34 * sy)
        header_bottom = title_y + t_bot
        grid_top = header_bottom + max(14 * sy, height * 0.020)
        strip_h = 64 * sy
        footer_top = height - strip_h
        grid_bottom = footer_top - max(16 * sy, height * 0.022)
    else:
        grid_top = float(config.get("top", 48)) * sy
        grid_bottom = height - float(config.get("bottom", 34)) * sy
        strip_h = 0.0
        footer_top = float(height)

    card_w = (width - 2 * sx0 - gapx * (cols - 1)) / cols
    card_h = (grid_bottom - grid_top - gapy * (rows - 1)) / rows

    # Card-relative type sizes: shrink with the card so text stays inside small tiles.
    label_px = max(6, round(min(16 * sx, card_w * 0.11, card_h * 0.105)))
    meta_px = max(5, round(min(12 * sx, card_w * 0.082, card_h * 0.078)))
    label_font = font(None, label_px)
    meta_font = font("/System/Library/Fonts/SFNSMono.ttf", meta_px)

    if chrome:
        draw.text((sx0, title_y), "SELF-IMPROVING GRID", font=title_font, fill=palette["ink"])
        tiles = f"{total} TILES \u00b7 {cols} \u00d7 {rows}"
        hmf = text_font(tiles, header_meta_font)
        hbox = draw.textbbox((0, 0), tiles, font=hmf)
        # Vertically centre the tile count on the title.
        title_mid = title_y + (t_top + t_bot) / 2
        draw.text((width - sx0 - (hbox[2] - hbox[0]), title_mid - (hbox[3] - hbox[1]) / 2 - hbox[1]), tiles, font=hmf, fill=palette["muted"])

    drift_amp = 3.0 * sy
    for i, item in enumerate(cards):
        row, col = divmod(i, cols)
        x = sx0 + col * (card_w + gapx)
        y = grid_top + row * (card_h + gapy)
        dark = item.get("dark") if item.get("dark") is not None else i in dark_indices
        fill = palette["dark"] if dark else palette["card"]
        fg = "#f4f3ee" if dark else palette["ink"]
        accent = palette["dark_muted"] if dark else palette["muted"]
        draw.rounded_rectangle((round(x), round(y), round(x + card_w), round(y + card_h)), radius=round(min(radius * sx, card_w * 0.16, card_h * 0.16)), fill=fill)

        pad_x = max(3.0, card_w * 0.07)
        inner_w = card_w - 2 * pad_x

        # Top strip: index at left, LIVE at right.
        idx = f"{i+1:02d}"
        strip_cy = y + card_h * 0.085
        mf = text_font(idx, meta_font)
        ibox = draw.textbbox((0, 0), idx, font=mf)
        draw.text((round(x + pad_x * 0.8) - ibox[0], strip_cy - (ibox[3] - ibox[1]) / 2 - ibox[1]), idx, font=mf, fill=accent)
        if (i + seed) % 4 == 0:
            live = "LIVE"
            lbox = draw.textbbox((0, 0), live, font=meta_font)
            draw.text((round(x + card_w - pad_x * 0.8 - (lbox[2] - lbox[0])) - lbox[0], strip_cy - (lbox[3] - lbox[1]) / 2 - lbox[1]), live, font=meta_font, fill=accent)

        # Meta line, centred, truncated to the inner width.
        if item.get("meta"):
            meta = fit_text(draw, str(item["meta"]), meta_font, inner_w)
            if meta:
                draw_centered(draw, meta, x + card_w / 2, y + card_h * 0.225, meta_font, accent)

        # Icon, strictly inside the middle zone (34%..68% of card height).
        delay = (i * .11) % 2.0
        drift = math.sin((t / 6.0 * math.pi * 2) + (delay * .75)) * drift_amp
        zone_top = y + card_h * 0.34
        zone_bot = y + card_h * 0.68
        zone_h = zone_bot - zone_top
        stroke = max(1, round(3 * sx))
        breathe = 1.0 + 0.035 * math.sin(t / 6.0 * math.pi * 2 + delay)
        max_by_h = (zone_h / 2 - drift_amp - stroke) / (ICON_EXTENT * 1.035)
        max_by_w = (inner_w / 2 - stroke) / (ICON_HALF_W * 1.035)
        icon_size = max(4.0, min(min(card_w, card_h) * .72, max_by_h, max_by_w))
        icx = x + card_w / 2
        icy = (zone_top + zone_bot) / 2 + drift
        draw_icon(draw, image, item["icon"], icx, icy, icon_size * breathe, fg, accent, t / 6.0 + delay, stroke)

        # Label zone (74%..95% of card height), up to two lines.
        lab_top = y + card_h * 0.74
        lab_bot = y + card_h * 0.95
        lines = fit_label_lines(draw, str(item.get("label", "")), label_font, inner_w)
        _, lh = _text_height(draw, "Ag", label_font)
        line_step = lh * 1.35
        avail = (lab_bot - lab_top) - 2 * drift_amp
        if len(lines) > 1 and line_step + lh > avail:
            lines = [fit_text(draw, str(item.get("label", "")), label_font, inner_w)]
        block_h = lh + line_step * (len(lines) - 1)
        first_cy = (lab_top + lab_bot) / 2 - block_h / 2 + lh / 2 + drift * 0.5
        for j, txt in enumerate(lines):
            draw_centered(draw, txt, x + card_w / 2, first_cy + j * line_step, label_font, fg)

    if chrome:
        draw.rectangle((0, round(footer_top), width, height), fill=palette["dark"])
        mid = footer_top + strip_h / 2
        lf = text_font("LOOP / 06:00", header_meta_font)
        lbox = draw.textbbox((0, 0), "LOOP / 06:00", font=lf)
        draw.text((round(sx0), mid - (lbox[3] - lbox[1]) / 2 - lbox[1]), "LOOP / 06:00", font=lf, fill="#f4f3ee")
        pulse = 3 + 2 * (.5 + .5 * math.sin(t / 2.4 * math.pi * 2))
        pcx = width - sx0 - 24 * sx
        ellipse(draw, (pcx - pulse, mid - pulse, pcx + pulse, mid + pulse), fill="#f4f3ee")
    return image


def main() -> int:
    parser=argparse.ArgumentParser(description="Render a monochrome card grid loop to MP4")
    parser.add_argument("--config",type=Path)
    parser.add_argument("--output",type=Path,default=Path("card-grid-preview.mp4"))
    parser.add_argument("--width",type=int,default=540)
    parser.add_argument("--height",type=int,default=720)
    parser.add_argument("--fps",type=int,default=24)
    parser.add_argument("--seconds",type=float,default=6.0)
    parser.add_argument("--ffmpeg",default=shutil.which("ffmpeg") or "ffmpeg")
    args=parser.parse_args()
    config:dict[str,Any]={}
    if args.config: config=json.loads(args.config.read_text(encoding="utf-8"))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="card-grid-frames-") as temp:
        frame_dir=Path(temp)
        count=round(args.fps*args.seconds)
        for i in range(count):
            frame=render_frame(config,args.width,args.height,i/args.fps)
            frame.save(frame_dir/f"frame_{i:04d}.png")
        command=[args.ffmpeg,"-y","-framerate",str(args.fps),"-i",str(frame_dir/"frame_%04d.png"),"-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(args.output)]
        subprocess.run(command,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    print(f"Wrote {args.output} ({args.width}x{args.height}, {args.seconds:g}s, {args.fps}fps)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
