# skills

这里集中存放我自己写的 Agent Skills，每个技能一个目录，放在 `skills/` 下面。

## 技能列表

| 技能 | 作用 |
| --- | --- |
| [monochrome-card-motion](skills/monochrome-card-motion/) | 生成暖灰色、黑白圆角卡片网格，以及可循环的卡片动效；也能把一个 Git 仓库的信息转成同样风格的卡片 |
| [x-profile-popout](skills/x-profile-popout/) | 把 X 主页截图和人像做成竖屏宣传片，镜头跟着蓝 V 踩字、跳过互动栏，最后人物探出相框 |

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

## x-profile-popout

[技能说明](skills/x-profile-popout/SKILL.md) · [配置和图层](skills/x-profile-popout/references/profile.md)

准备 X 主页顶部、帖子正文、完整照片与互动栏的截图。相邻截图保留一段相同内容，便于对齐。也可以直接提供人像原片。已确认认证的账号使用蓝 V，其他账号使用蓝色星标。

安装技能后，附上素材并输入以下请求。

> 用 $x-profile-popout 把我的主页截图和人像做成 16 秒的竖屏宣传片。让蓝 V 跳过互动栏，再让人物从照片里探出来。

默认输出 1080 × 1920、60 帧/秒的 MP4、出框特写、封面和可编辑的 Remotion 工程。人物出框使用照片分层合成。

本地渲染需要 Node.js、npm、FFmpeg、ffprobe 和装有 Pillow、NumPy、OpenCV 的 Python。macOS 可用 Swift 和 Vision 自动抠像，其他系统可用透明 PNG 或人像蒙版。个人预设和成片保存在本机。
