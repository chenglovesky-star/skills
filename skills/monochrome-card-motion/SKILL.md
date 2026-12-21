---
name: monochrome-card-motion
description: Create warm-gray monochrome rounded-card grids and loopable motion graphics with crisp vector icons, compact labels, and staggered tile animation. Use for posters, social visuals, UI-like system maps, and short looping animations inspired by the supplied reference style.
---

# Monochrome Card Motion

Build this visual language as editable vector output first. The provided reference is a style direction with a warm-gray canvas, off-white and near-black rounded cards, thin geometric line icons, compact grotesk labels, and restrained system-like metadata. Use the user's subject and copy while preserving that grammar.

## Workflow

1. Identify the target format. Default to a portrait card wall. Use five columns and six rows unless the brief specifies another grid.
2. Choose the content for each tile. Give each tile one simple icon, one short label, and optional two-character index or tiny status marker.
3. Keep the palette narrow. Start with canvas `#d8d6d1`, card `#f0efeb`, ink `#171717`, muted `#8a8984`, and dark card `#1d1d1d`.
4. Generate vector output with the bundled script. It writes a standalone SVG and an HTML preview with the animation inline.
5. Check the SVG in a browser at the intended aspect ratio. Check reduced-motion behavior and label wrapping before calling it finished.
6. If a raster or video deliverable is requested, use the SVG/HTML as the source for the project's existing capture pipeline. Do not redesign the artwork as a photoreal image.

Read [references/style-guide.md](references/style-guide.md) for the detailed visual and motion rules when the brief needs more than the defaults.

## Generate a starting point

```bash
python3 scripts/build_grid.py \
  --output-dir ./card-grid-output \
  --chrome \
  --seed 21
```

The output contains `card-grid.svg`, `card-grid.html`, and `card-grid-config.json`. Open `card-grid.html` in a browser to preview the loop. The SVG remains usable as a static image when `--no-animate` is passed.

## Render a video preview

When the user wants to see an actual video file, use the optional Pillow + FFmpeg renderer. It creates a six-second H.264 loop from the same card grammar.

```bash
python3 scripts/render_video.py \
  --config ./card-grid-output/card-grid-config.json \
  --output ./card-grid-output/card-grid-preview.mp4 \
  --width 540 --height 720 --fps 24 --seconds 6
```

The renderer is intended for previews and short social clips. Keep the SVG/HTML as the editable source of truth.

## Turn Git metadata into cards

Use the read-only Git adapter when the visual should describe a repository. It reads branch, remote, latest commit, worktree state, file count, languages, authors, tags, and representative files. It does not commit, push, clone, or alter the repository.

```bash
python3 scripts/git_cards.py \
  --repo /path/to/repository \
  --output ./git-card-config.json

python3 scripts/build_grid.py \
  --config ./git-card-config.json \
  --output-dir ./git-card-output

python3 scripts/render_video.py \
  --config ./git-card-config.json \
  --output ./git-card-output/git-card-preview.mp4
```

Pushes remain a separate operation. Only push after the target remote, branch, and authorization are explicit.

## Customize with JSON

Use `--config` when the user supplies exact labels or a custom palette. The config supports `width`, `height`, `cols`, `rows`, `gap`, `margin_x`, `top`, `bottom`, `radius`, `animate`, `chrome`, `seed`, `dark_indices`, `palette`, and `cards`. Each card can be a string or an object with `label`, `icon`, optional `meta`, and optional `dark` fields.

```json
{
  "width": 1080,
  "height": 1440,
  "cols": 5,
  "rows": 6,
  "animate": true,
  "chrome": false,
  "cards": [
    {"label": "Signal Scout", "icon": "globe"},
    {"label": "Queue Keeper", "icon": "checklist", "dark": true}
  ]
}
```

Available icon names include `bars`, `stripes`, `globe`, `orb`, `ring`, `face`, `egg`, `dots`, `pie`, `grid`, `checker`, `tree`, `mesh`, `loose`, `wave`, `split`, `sun`, `meter`, `droplet`, `plug`, `checklist`, and `crew`. Unknown names fall back to a simple face mark.

## Quality bar

- The grid reads immediately at thumbnail size.
- Dark cards are accents rather than a checkerboard pattern.
- Labels fit inside their cards without touching the icon.
- Strokes and corner radii are consistent across tiles.
- Animation is quiet, loopable, and still legible while moving.
- No platform controls, watermarks, or copied brand marks are added unless requested.
