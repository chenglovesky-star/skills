---
name: x-profile-popout
description: 用 X（Twitter）个人主页截图、置顶帖和人像制作蓝 V 跟拍宣传视频。适用于蓝 V 踩字、沿线下滑、互动栏弹跳、从手中飞起、人物探出相框等主页动效，也可用本机预设更新同款视频。可导出 MP4、特写、封面和 Remotion 工程。
---

# X 主页蓝 V 出框动效

按用户的请求直接完成本地制作。默认镜头为 16 秒、9∶16、1080 × 1920、60 fps，含原创立体声音效。用户指定画幅、时长或节奏时，在生成的工程里同步修改合成尺寸、镜头、声音及导出时间和校验条件。

## 选择素材

- 用户明确说沿用自己的主页、原来那版或个人预设时，可用 `@me`。它读取本机 `~/.config/x-profile-popout/default.json`。先确认文件存在且账号与本次要求相符。日期和数字是当时的快照。需要更新时以新截图或用户给出的数据为准。
- 新账号或新照片走独立配置。读 [配置和图层](references/profile.md)，自己从用户给的图片识别文案、裁切头像和照片，写好 JSON。无需用户填表。不要把旧人像、眼睑、手指、统计或认证状态带进新账号。
- 用户问截图方法时，说明同一字号连续截主页顶部、置顶帖正文与照片上沿、完整照片及互动栏。前两屏用关注数和按钮对齐，后两屏用相框上沿和发丝对齐。长截图、独立头像和人像原片也能用。只在缺少影响目标的关键信息时再问。
- 只填能确认的互动数，缺失项留空。蓝 V 用于已确认的认证主页。其余账号默认使用蓝色星标。主页按访客视角重绘，避开生日、通知、编辑按钮和浮动加号。
- 以静态照片做前景越过相框、背景后退和投影分离。只有实际能看到手时才设置手部遮挡。未提供合适的眼睑图层时不做眨眼。若要求真人走出画面，需要有迈步的全身素材和单独的动态抠像，不能把这里的照片位移说成实拍走路。

## 制作

以下命令从技能根目录运行。使用装有 Pillow、NumPy、OpenCV 的 Python，另需 Node.js、npm、FFmpeg 和 ffprobe。首次渲染在新工程内按锁文件安装依赖。macOS 可用 Swift 和 Vision 自动抠像，其余环境可以用透明人像或配套蒙版。脚本没有上传图片的步骤。

选一条创建命令。使用绝对路径，每次新建工程目录以保留旧版本。对同一账号仅改文案或数字时，可以加 `--update` 指向仅含改动的 JSON，未变字段会保留。

```bash
python scripts/create.py @me "$PROJECT"
python scripts/create.py @me "$PROJECT" --update "$CHANGES"
python scripts/create.py "$CONFIG" "$PROJECT"
```

检查 `preview/layers.jpg` 的照片、透明人像和背景。对新素材先跑样片。注意 `preview/check.jpg` 中昵称、文字落点、互动数字、手指遮挡、头顶和署名。修改构图后复核。只要求预览时交付样片即可。

```bash
python scripts/render.py "$PROJECT" --draft
python scripts/render.py "$PROJECT"
```

## 交付

正式渲染会检查视频解码、音画时长、帧数和尺寸。查看 `exports/check.jpg` 后交付 `exports/profile.mp4`，按需要附上 `popout.mp4`、`cover.jpg` 和 `project.zip`。告知影响成片的合成动作或缺失素材。工程包含本次人像和文案，通用技能包应只包含技能目录。未经要求不要公开发布。

出错时保留素材和已有视频。若成片已完成但导出中断，可修正原因后运行 `python scripts/render.py "$PROJECT" --export-only`。新照片的调整、运行条件和可选参数见 [配置和图层](references/profile.md)。
