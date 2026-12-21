# skills

这里集中存放我自己写的 Agent Skills，每个技能一个目录，放在 `skills/` 下面。

## 技能列表

| 技能 | 作用 |
| --- | --- |
| [monochrome-card-motion](skills/monochrome-card-motion/) | 生成暖灰色、黑白圆角卡片网格，以及可循环的卡片动效；也能把一个 Git 仓库的信息转成同样风格的卡片 |

## monochrome-card-motion

![effects-center-v2 仓库卡片示例](skills/monochrome-card-motion/examples/effects-center-git.gif)

上图是用本地仓库 `effects-center-v2` 生成的示例：仓库名、分支、HEAD、工作区状态、提交数、文件数、语言、作者、标签、远程地址和最近提交都会变成卡片。

它能做三件事：

- 按配置生成 SVG 卡片网格和 HTML 预览（`build_grid.py`）
- 读取本地 Git 仓库信息，生成卡片配置（`git_cards.py`，只读，不会提交或推送）
- 把卡片配置渲染成 6 秒的 MP4 预览（`render_video.py`）

### 依赖

- Python 3.9+
- 生成 SVG / HTML、读取 Git 信息：只用 Python 标准库和 `git`
- 渲染 MP4：需要 [Pillow](https://python-pillow.org/)（`pip install pillow`）和 `ffmpeg`
- 卡片里有中文时，需要系统装有中文字体。macOS 自带苹方；Linux 可以安装 `fonts-noto-cjk`

### 快速使用

生成默认卡片网格：

```bash
cd skills/monochrome-card-motion

python3 scripts/build_grid.py \
  --output-dir ./card-grid-output \
  --chrome \
  --seed 21
```

把一个 Git 仓库做成卡片，再渲染成视频：

```bash
cd skills/monochrome-card-motion

python3 scripts/git_cards.py \
  --repo /path/to/your/repository \
  --output ./git-card-config.json

python3 scripts/build_grid.py \
  --config ./git-card-config.json \
  --output-dir ./git-card-output

python3 scripts/render_video.py \
  --config ./git-card-config.json \
  --output ./git-card-output/git-card-preview.mp4
```

用示例配置重新渲染：

```bash
cd skills/monochrome-card-motion

python3 scripts/render_video.py \
  --config ./examples/effects-center-git-config.json \
  --output ./git-card-preview.mp4 \
  --width 540 --height 720 --fps 24 --seconds 6
```

更多用法见 [skills/monochrome-card-motion/SKILL.md](skills/monochrome-card-motion/SKILL.md)，视觉规范见 [references/style-guide.md](skills/monochrome-card-motion/references/style-guide.md)。
