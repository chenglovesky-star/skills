#!/usr/bin/env python3
"""Build a deterministic monochrome rounded-card grid as SVG and HTML.

The output is intentionally vector-native so the same design can be edited,
scaled, and animated without raster drift.
"""
from __future__ import annotations

import argparse
import html
import json
import math
import random
from pathlib import Path
from typing import Any

PALETTE = {
    "canvas": "#d8d6d1",
    "card": "#f0efeb",
    "ink": "#171717",
    "muted": "#8a8984",
    "dark": "#1d1d1d",
    "dark_muted": "#7f7f7b",
}

DEFAULT_LABELS = [
    "Self Improvement", "Archivist", "Samwise", "Kilo", "Bot Improver",
    "FillUpBot", "Dr Eggbot", "Workflow Builder", "Senior Repair", "Persistent Memory",
    "Bot Fleet Manager", "Alfred", "Bot Auditor", "Loose Ends", "Health Check",
    "Cloner", "Usage Maximizer", "Credit Saver", "Penny DOGE", "Burn Watch",
    "Signal Meter", "Usage Monitor", "Daily Meter", "Plug Boss", "Task Bot",
    "Pattern Scout", "Merge Helper", "Build Crew", "Memory Keeper", "Roster Bot",
]
DEFAULT_ICONS = [
    "bars", "stripes", "globe", "orb", "ring", "face", "egg", "dots", "pie", "grid",
    "checker", "tree", "mesh", "loose", "wave", "split", "sun", "dots", "pie", "droplet",
    "meter", "face", "globe", "plug", "checklist", "bars", "mesh", "crew", "ring", "grid",
]


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def split_label(label: str) -> list[str]:
    words = label.strip().split()
    if len(label) <= 16 or len(words) < 2:
        return [label.strip()]
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and len(candidate) > 15:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines[:2]


def line(x1: float, y1: float, x2: float, y2: float, stroke: str, width: float = 3.0, opacity: float = 1.0) -> str:
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" stroke-width="{width:.2f}" opacity="{opacity:.2f}" />'


def circle(cx: float, cy: float, r: float, stroke: str, width: float = 3.0, fill: str = "none", opacity: float = 1.0) -> str:
    return f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" stroke="{stroke}" stroke-width="{width:.2f}" fill="{fill}" opacity="{opacity:.2f}" />'


def path(d: str, stroke: str, width: float = 3.0, fill: str = "none", opacity: float = 1.0, dash: str | None = None) -> str:
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{width:.2f}" fill="{fill}" opacity="{opacity:.2f}"{extra} />'


def dot(cx: float, cy: float, r: float, fill: str, opacity: float = 1.0) -> str:
    return f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" opacity="{opacity:.2f}" />'


def icon_svg(kind: str, cx: float, cy: float, size: float, fg: str, accent: str, seed: int) -> str:
    """Return one icon from a deliberately small, repeatable visual grammar."""
    r = size * 0.38
    sw = max(2.2, size * 0.028)
    out: list[str] = [f'<g class="icon" stroke-linecap="round" stroke-linejoin="round">']
    if kind == "stripes":
        clip_id = f"stripe-clip-{seed}"
        out += [f'<defs><clipPath id="{clip_id}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" /></clipPath></defs>', f'<g clip-path="url(#{clip_id})">', circle(cx, cy, r, fg, sw)]
        for i in range(-3, 4):
            x = cx + i * size * 0.12
            out.append(line(x - size * 0.16, cy + r * 1.15, x + size * 0.27, cy - r * 1.15, fg, sw))
        out.append('</g>')
    elif kind == "globe":
        out += [circle(cx, cy, r, fg, sw), path(f"M {cx-r:.2f} {cy:.2f} Q {cx:.2f} {cy-r*0.45:.2f} {cx+r:.2f} {cy:.2f} Q {cx:.2f} {cy+r*0.45:.2f} {cx-r:.2f} {cy:.2f}", fg, sw), path(f"M {cx:.2f} {cy-r:.2f} Q {cx-size*0.15:.2f} {cy:.2f} {cx:.2f} {cy+r:.2f} Q {cx+size*0.15:.2f} {cy:.2f} {cx:.2f} {cy-r:.2f}", fg, sw), line(cx-r, cy, cx+r, cy, fg, sw)]
        out += [path(f"M {cx-size*0.14:.2f} {cy+size*0.08:.2f} q {size*0.08:.2f} {-size*0.16:.2f} {size*0.16:.2f} 0 q {size*0.08:.2f} {-size*0.16:.2f} {size*0.16:.2f} 0", fg, sw)]
    elif kind in {"face", "ring", "egg", "orb"}:
        fill = fg if kind in {"face", "egg"} else "none"
        outline = fg if kind != "orb" else accent
        out.append(circle(cx, cy, r, outline, sw, fill=fill))
        eye = "#f4f3ee" if fill != "none" else fg
        out += [path(f"M {cx-size*0.16:.2f} {cy+size*0.01:.2f} q {size*0.07:.2f} {-size*0.13:.2f} {size*0.14:.2f} 0 q {size*0.07:.2f} {-size*0.13:.2f} {size*0.14:.2f} 0", eye, sw), path(f"M {cx-size*0.01:.2f} {cy+size*0.01:.2f} q {size*0.07:.2f} {-size*0.13:.2f} {size*0.14:.2f} 0 q {size*0.07:.2f} {-size*0.13:.2f} {size*0.14:.2f} 0", eye, sw)]
        if kind == "egg":
            out.append(line(cx-r*0.5, cy+r*0.28, cx-r*0.75, cy+r*0.55, eye, sw))
    elif kind == "bars":
        base = cy + size * 0.25
        heights = [0.28, 0.5, 0.38, 0.72, 0.46]
        for i, h in enumerate(heights):
            x = cx - size * 0.3 + i * size * 0.15
            out.append(line(x, base, x, base - size * h, fg, sw))
        out.append(line(cx-size*.36, base, cx+size*.37, base, fg, sw))
        out.append(path(f"M {cx-size*.35:.2f} {cy-size*.04:.2f} q {size*.11:.2f} {-size*.08:.2f} {size*.22:.2f} 0 t {size*.22:.2f} 0", fg, sw))
    elif kind == "dots":
        for yy in range(-2, 3):
            for xx in range(-2, 3):
                if (xx + yy + seed) % 3 != 0:
                    out.append(dot(cx + xx*size*.12, cy + yy*size*.12, size*.028, fg))
        out.append(path(f"M {cx-size*.08:.2f} {cy+size*.16:.2f} l {size*.06:.2f} {-size*.28:.2f} M {cx+size*.08:.2f} {cy+size*.16:.2f} l {size*.06:.2f} {-size*.28:.2f}", fg, sw*1.2))
    elif kind == "pie":
        out += [circle(cx, cy, r, fg, sw), path(f"M {cx:.2f} {cy:.2f} L {cx:.2f} {cy-r:.2f} A {r:.2f} {r:.2f} 0 0 1 {cx+r:.2f} {cy:.2f} Z", fg, sw, fill=fg), line(cx, cy, cx-size*.08, cy-size*.2, accent, sw)]
    elif kind in {"grid", "checker", "mesh"}:
        n = 5 if kind != "mesh" else 4
        step = size * 0.12
        start = cx - step * (n-1)/2
        for i in range(n):
            for j in range(n):
                fill = fg if kind == "checker" and (i+j+seed) % 2 == 0 else "none"
                out.append(f'<rect x="{start+i*step-step*.42:.2f}" y="{cy-size*.25+j*step-step*.42:.2f}" width="{step*.84:.2f}" height="{step*.84:.2f}" fill="{fill}" stroke="{fg}" stroke-width="{sw*.55:.2f}" />')
    elif kind == "loose":
        out += [circle(cx-size*.15, cy, size*.19, fg, sw, fill="none", opacity=.9), path(f"M {cx-size*.02:.2f} {cy+size*.02:.2f} C {cx+size*.1:.2f} {cy-size*.32:.2f}, {cx+size*.2:.2f} {cy+size*.3:.2f}, {cx+size*.36:.2f} {cy-size*.05:.2f} S {cx+size*.48:.2f} {cy-size*.22:.2f}, {cx+size*.48:.2f} {cy+size*.22:.2f}", fg, sw), line(cx+size*.28, cy-size*.28, cx+size*.48, cy-size*.28, fg, sw)]
    elif kind == "plug":
        out += [f'<rect x="{cx-size*.22:.2f}" y="{cy-size*.12:.2f}" width="{size*.34:.2f}" height="{size*.24:.2f}" rx="{size*.04:.2f}" fill="{fg}" />', line(cx-size*.02, cy-size*.04, cx+size*.35, cy-size*.04, fg, sw*1.4), line(cx+size*.1, cy-size*.22, cx+size*.1, cy-size*.4, fg, sw), line(cx+size*.22, cy-size*.22, cx+size*.22, cy-size*.4, fg, sw), circle(cx+size*.48, cy+size*.2, size*.08, fg, sw*.8, fill="none")]
    elif kind == "checklist":
        for i in range(3):
            yy = cy - size*.2 + i*size*.16
            out += [circle(cx-size*.28, yy, size*.035, fg, sw*.55, fill=fg), line(cx-size*.14, yy, cx+size*.32, yy, fg, sw)]
    elif kind == "meter":
        out += [path(f"M {cx-r:.2f} {cy+size*.17:.2f} A {r:.2f} {r:.2f} 0 0 1 {cx+r:.2f} {cy+size*.17:.2f}", fg, sw), line(cx, cy+size*.17, cx+size*.2, cy-size*.12, fg, sw), circle(cx, cy+size*.17, size*.04, fg, sw, fill=fg)]
    elif kind == "split":
        out += [circle(cx-size*.18, cy, r, fg, sw), circle(cx+size*.18, cy, r, fg, sw), line(cx, cy-r, cx, cy+r, fg, sw), path(f"M {cx-size*.28:.2f} {cy+size*.02:.2f} q {size*.07:.2f} {-size*.13:.2f} {size*.14:.2f} 0", accent, sw)]
    elif kind == "sun":
        out.append(circle(cx, cy, r*.62, fg, sw))
        for i in range(8):
            a = math.pi * 2 * i / 8
            out.append(line(cx+math.cos(a)*r*.78, cy+math.sin(a)*r*.78, cx+math.cos(a)*r, cy+math.sin(a)*r, fg, sw))
    elif kind == "droplet":
        out.append(path(f"M {cx:.2f} {cy-r:.2f} C {cx-r*.75:.2f} {cy-size*.05:.2f}, {cx-r*.65:.2f} {cy+r*.72:.2f}, {cx:.2f} {cy+r:.2f} C {cx+r*.65:.2f} {cy+r*.72:.2f}, {cx+r*.75:.2f} {cy-size*.05:.2f}, {cx:.2f} {cy-r:.2f} Z", fg, sw, fill="none"))
    elif kind == "tree":
        out += [line(cx, cy-size*.25, cx, cy+size*.27, fg, sw), path(f"M {cx:.2f} {cy-size*.2:.2f} q {-size*.22:.2f} {-size*.16:.2f} {-size*.29:.2f} {size*.06} M {cx:.2f} {cy-size*.02:.2f} q {size*.22:.2f} {-size*.16:.2f} {size*.29:.2f} {size*.06}", fg, sw)]
        for i, dx in enumerate([-0.25, 0, 0.25]):
            out.append(circle(cx+size*dx, cy-size*.32+abs(dx)*size*.12, size*.08, fg, sw*.6, fill=fg))
    elif kind == "wave":
        out += [path(f"M {cx-r:.2f} {cy:.2f} q {size*.1:.2f} {-size*.18:.2f} {size*.2:.2f} 0 t {size*.2:.2f} 0 t {size*.2:.2f} 0 t {size*.2:.2f} 0", fg, sw), line(cx-r, cy+size*.18, cx+r, cy+size*.18, fg, sw*.7, opacity=.6)]
    elif kind == "crew":
        for i in range(3):
            px = cx-size*.25+i*size*.25
            out += [circle(px, cy-size*.05, size*.1, fg, sw*.7, fill=fg), path(f"M {px-size*.13:.2f} {cy+size*.2:.2f} q {size*.13:.2f} {-size*.18:.2f} {size*.26:.2f} 0", fg, sw*.8)]
    else:
        out += [circle(cx, cy, r, fg, sw), path(f"M {cx-size*.16:.2f} {cy+size*.02:.2f} q {size*.07:.2f} {-size*.12:.2f} {size*.14:.2f} 0 q {size*.07:.2f} {-size*.12:.2f} {size*.14:.2f} 0", fg, sw)]
    out.append('</g>')
    return ''.join(out)


def card_data(config: dict[str, Any]) -> list[dict[str, Any]]:
    raw = config.get("cards")
    if not raw:
        raw = DEFAULT_LABELS
    result: list[dict[str, Any]] = []
    for i, item in enumerate(raw):
        if isinstance(item, str):
            result.append({"label": item, "icon": DEFAULT_ICONS[i % len(DEFAULT_ICONS)]})
        else:
            result.append({
                "label": str(item.get("label", f"Card {i+1}")),
                "icon": str(item.get("icon", DEFAULT_ICONS[i % len(DEFAULT_ICONS)])),
                "dark": item.get("dark"),
                "meta": item.get("meta"),
            })
    return result


def build_svg(config: dict[str, Any]) -> str:
    width = int(config.get("width", 1080))
    height = int(config.get("height", 1440))
    cols = int(config.get("cols", 5))
    rows = int(config.get("rows", 6))
    gap = float(config.get("gap", 18))
    margin_x = float(config.get("margin_x", 28))
    top = float(config.get("top", 84))
    bottom = float(config.get("bottom", 34))
    radius = float(config.get("radius", 26))
    animate = bool(config.get("animate", True))
    chrome = bool(config.get("chrome", False))
    seed = int(config.get("seed", 21))
    rng = random.Random(seed)
    palette = {**PALETTE, **config.get("palette", {})}
    cards = card_data(config)
    total = cols * rows
    if len(cards) < total:
        cards += [{"label": f"Card {i+1}", "icon": DEFAULT_ICONS[i % len(DEFAULT_ICONS)]} for i in range(len(cards), total)]
    cards = cards[:total]
    card_w = (width - margin_x * 2 - gap * (cols - 1)) / cols
    card_h = (height - top - bottom - gap * (rows - 1)) / rows
    dark_indices = {2, 4, 13, 15, 22, 27}
    if "dark_indices" in config:
        dark_indices = set(int(i) for i in config["dark_indices"])

    css = """
    .card { transform-box: fill-box; transform-origin: center; }
    .card-inner { transform-box: fill-box; transform-origin: center; }
    @keyframes cardDrift { 0%, 100% { transform: translateY(0px) rotate(0deg); } 50% { transform: translateY(-4px) rotate(0.25deg); } }
    @keyframes iconBreath { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.035); } }
    @keyframes dotBlink { 0%, 78%, 100% { opacity: .35; } 84% { opacity: 1; } }
    @media (prefers-reduced-motion: reduce) { .card-inner, .icon, .status-dot { animation: none !important; } }
    """ if animate else ""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Monochrome rounded card grid">', f'<rect width="{width}" height="{height}" fill="{esc(palette["canvas"])}"/>']
    if css:
        out.append(f'<style>{css}</style>')
    if chrome:
        out += [
            f'<text x="{margin_x}" y="52" font-family="Arial, Helvetica, sans-serif" font-size="34" font-weight="700" fill="{palette["ink"]}" opacity=".9">SELF-IMPROVING GRID</text>',
            f'<text x="{width-margin_x}" y="50" text-anchor="end" font-family="Arial, Helvetica, sans-serif" font-size="15" letter-spacing="2" fill="{palette["muted"]}">30 TILES · 5 × 6</text>',
        ]
    for i, item in enumerate(cards):
        row, col = divmod(i, cols)
        x = margin_x + col * (card_w + gap)
        y = top + row * (card_h + gap)
        is_dark = item.get("dark") if item.get("dark") is not None else i in dark_indices
        fill = palette["dark"] if is_dark else palette["card"]
        fg = "#f4f3ee" if is_dark else palette["ink"]
        accent = palette["dark_muted"] if is_dark else palette["muted"]
        label_lines = split_label(item["label"])
        icon_size = min(card_w, card_h) * 0.72
        delay = (i * 0.11) % 2.0
        inner_style = f' style="animation-delay:{delay:.2f}s"' if animate else ""
        icon_style = f' style="animation:iconBreath 6s ease-in-out {delay:.2f}s infinite"' if animate else ""
        out.append(f'<g class="card" data-index="{i}" transform="translate({x:.2f} {y:.2f})">')
        out.append(f'<rect x="0" y="0" width="{card_w:.2f}" height="{card_h:.2f}" rx="{radius}" fill="{fill}" />')
        out.append(f'<g class="card-inner"{inner_style}>')
        out.append(f'<text x="16" y="22" font-family="Arial, Helvetica, sans-serif" font-size="12" fill="{accent}">{i+1:02d}</text>')
        if item.get("meta"):
            meta = str(item["meta"])[:26]
            out.append(f'<text x="{card_w/2:.2f}" y="40" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="10" letter-spacing=".3" fill="{accent}">{esc(meta)}</text>')
        out.append(f'<g{icon_style}>{icon_svg(item["icon"], card_w/2, card_h*0.43, icon_size, fg, accent, seed+i)}</g>')
        label_y = card_h - 22 - (len(label_lines)-1)*17
        for j, label_line in enumerate(label_lines):
            out.append(f'<text x="{card_w/2:.2f}" y="{label_y+j*17:.2f}" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="16" font-weight="700" fill="{fg}">{esc(label_line)}</text>')
        # A tiny system annotation reinforces the reference's utilitarian tone.
        if (i + seed) % 4 == 0:
            out.append(f'<text x="{card_w-16:.2f}" y="22" text-anchor="end" font-family="Arial, Helvetica, sans-serif" font-size="10" letter-spacing="1" fill="{accent}">LIVE</text>')
        out.append('</g></g>')
    if chrome:
        status_style = ' style="animation:dotBlink 2.4s ease-in-out infinite"' if animate else ""
        out += [
            f'<rect x="0" y="{height-72}" width="{width}" height="72" fill="{palette["dark"]}" opacity=".96"/>',
            f'<text x="{margin_x}" y="{height-30}" font-family="Arial, Helvetica, sans-serif" font-size="16" letter-spacing="2" fill="#f4f3ee">LOOP / 06:00</text>',
            f'<circle class="status-dot" cx="{width-margin_x-24}" cy="{height-36}" r="5" fill="#f4f3ee"{status_style}/>',
        ]
    out.append('</svg>')
    return ''.join(out)


def build_html(svg: str, title: str = "Monochrome Card Motion") -> str:
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<style>
  :root {{ color-scheme: dark; }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; min-height: 100%; background: #111; }}
  body {{ display: grid; place-items: center; padding: 24px; font-family: Arial, Helvetica, sans-serif; }}
  .stage {{ width: min(100%, 540px); box-shadow: 0 24px 80px rgba(0,0,0,.35); }}
  svg {{ display: block; width: 100%; height: auto; }}
</style>
</head>
<body><main class="stage">{svg}</main></body>
</html>
'''


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a monochrome rounded-card grid as SVG and HTML")
    parser.add_argument("--config", type=Path, help="JSON config file")
    parser.add_argument("--output-dir", type=Path, default=Path("./card-grid-output"))
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--cols", type=int)
    parser.add_argument("--rows", type=int)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--animate", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--chrome", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--title", default="Monochrome Card Motion")
    args = parser.parse_args()

    config: dict[str, Any] = {}
    if args.config:
        config = json.loads(args.config.read_text(encoding="utf-8"))
    for key in ("width", "height", "cols", "rows", "seed"):
        value = getattr(args, key)
        if value is not None:
            config[key] = value
    if args.animate is not None:
        config["animate"] = args.animate
    if args.chrome is not None:
        config["chrome"] = args.chrome

    args.output_dir.mkdir(parents=True, exist_ok=True)
    svg = build_svg(config)
    (args.output_dir / "card-grid.svg").write_text(svg, encoding="utf-8")
    (args.output_dir / "card-grid.html").write_text(build_html(svg, args.title), encoding="utf-8")
    (args.output_dir / "card-grid-config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output_dir / 'card-grid.svg'}")
    print(f"Wrote {args.output_dir / 'card-grid.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
