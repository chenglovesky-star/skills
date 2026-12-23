"""Normalize a supplied portrait, create the reveal layers and measure the hairline."""

from pathlib import Path
import shutil, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageOps, ImageFilter

cv2.setNumThreads(3)
W, H = 1092, 1456
SIZE = W, H
LZ = Image.Resampling.LANCZOS


def img(root, spec):
    if isinstance(spec, str):
        spec = {"file": spec}
    path = root / Path(spec["file"]).expanduser()
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGBA")
    if "crop" in spec:
        x, y, w, h = map(int, spec["crop"])
        if min(x, y) < 0 or min(w, h) < 2 or x + w > im.width or y + h > im.height:
            raise ValueError(f"裁切范围超出 {path.name} 的原始尺寸 {im.size}")
        im = im.crop((x, y, x + w, y + h))
    return im


def rect(values):
    x, y, w, h = map(int, values)
    if min(x, y) < 0 or min(w, h) <= 0 or x + w > W or y + h > H:
        raise ValueError("坐标超出 1092 × 1456 的标准照片范围")
    return x, y, w, h


def normalize(im, center):
    return ImageOps.fit(im, SIZE, LZ, centering=center)


def make_mask(root, config, im, center, preview):
    if "mask" in config:
        matte = img(root, config["mask"])
        channel = (
            matte.getchannel("A")
            if matte.getchannel("A").getextrema()[0] < 230
            else matte.convert("L")
        )
        return normalize(channel, center)
    if im.getchannel("A").getextrema()[0] < 230:
        return im.getchannel("A")
    if sys.platform != "darwin" or not shutil.which("swift"):
        raise ValueError(
            "缺少 macOS Vision。请提供与照片对齐的 mask 或透明 PNG，也可选 popout=false 输出照片卡片。"
        )
    subprocess.run(
        [
            "swift",
            str(Path(__file__).with_name("person.swift")),
            str(preview / "still.png"),
            str(preview / "seg.png"),
        ],
        check=True,
    )
    return (
        Image.open(preview / "seg.png")
        .convert("L")
        .resize(SIZE, LZ)
        .filter(ImageFilter.GaussianBlur(0.8))
    )


def remove_subject(im, a):
    # Inpaint on a small canvas, feather only the boundary and preserve the real wall outside it.
    rgb = np.asarray(im)
    cover = cv2.dilate(
        (np.asarray(a) > 5).astype(np.uint8) * 255, np.ones((27, 27), np.uint8)
    )
    th = cv2.resize(rgb, (182, 243), interpolation=cv2.INTER_AREA)
    cut = cv2.resize(cover, (182, 243), interpolation=cv2.INTER_AREA)
    plate = cv2.inpaint(th, cut, 4, cv2.INPAINT_TELEA)
    fill = Image.fromarray(
        cv2.resize(plate, SIZE, interpolation=cv2.INTER_CUBIC)
    ).filter(ImageFilter.GaussianBlur(10))
    return Image.composite(
        fill, im, Image.fromarray(cover).filter(ImageFilter.GaussianBlur(5))
    )


def layers(root, config, scene, public, preview):
    center = tuple(config.get("center", [0.5, 0.5]))
    if len(center) != 2 or any(not 0 <= v <= 1 for v in center):
        raise ValueError("center 需要两个 0 到 1 之间的数")
    im = normalize(img(root, config["portrait"]), center)
    for region in config.get("patches", []):
        x, y, w, h = rect(region[:4])
        sx, sy, _, _ = rect([*region[4:], w, h])
        tile = im.crop((sx, sy, sx + w, sy + h))
        im.paste(tile, (x, y))
    still = Image.new("RGB", SIZE, "#586b88")
    still.paste(im, (0, 0), im.getchannel("A"))
    still.save(preview / "still.png")
    if not scene["popout"]:
        cut = Image.new("RGBA", SIZE)
        plate = still
    elif "cut" in config:
        cut = normalize(img(root, config["cut"]), center)
        if cut.getchannel("A").getextrema()[0] > 220:
            raise ValueError("cut 必须带透明通道")
        plate = (
            normalize(img(root, config["plate"]), center).convert("RGB")
            if "plate" in config
            else remove_subject(still, cut.getchannel("A"))
        )
    else:
        a = make_mask(root, config, im, center, preview)
        cut = im.copy()
        cut.putalpha(a)
        if "plate" in config:
            plate = normalize(img(root, config["plate"]), center).convert("RGB")
        elif im.getchannel("A").getextrema()[0] < 230:
            plate = Image.new("RGB", SIZE, "#586b88")
        else:
            plate = remove_subject(still, a)
    a = cut.getchannel("A")
    a.save(preview / "mask.png")
    if scene["popout"]:
        mask = np.asarray(a) > 115
        ys = np.flatnonzero(mask.sum(1) > 18)
        if not len(ys) or not 0.012 < mask.mean() < 0.97:
            raise ValueError("没有得到清晰的人像边界。请调整裁切或提供透明人像。")
        hair = int(ys[0])
        head = np.where(mask[hair : hair + 177])[1]
        x0, x1 = np.percentile(head, [3, 97])
        face = (x0 + x1) * 0.5
        zoom = float(np.clip(365 / max(1, x1 - x0), 1.18, 1.85))
        zoom = max(zoom, 1810 / max(H - hair, 1))
        if hair > 520:
            print("提示：人物上方留白较大，请看 preview/layers.jpg 并酌情重裁。")
    else:
        hair, face, zoom = 0, 546, 1
    scene.update(
        hair=int(config.get("hair", hair)),
        faceX=int(config.get("faceX", face)),
        zoom=round(float(config.get("zoom", min(2.2, zoom))), 3),
    )
    if (
        not 0 <= scene["hair"] < H
        or not 0 <= scene["faceX"] < W
        or not 1 <= scene["zoom"] <= 3
    ):
        raise ValueError("请检查发顶、脸部横坐标和放大倍数")
    shadow = Image.new("RGBA", SIZE, (4, 12, 40, 0))
    shadow.putalpha(a.filter(ImageFilter.GaussianBlur(15)))
    for name, frame in [
        ("still", still),
        ("cut", cut),
        ("plate", plate),
        ("shadow", shadow),
    ]:
        frame.save(public / (name + ".png"))
    hand = config.get("hand")
    scene.update(hand=None, blink=None, fingers=False)
    if hand:
        hx, hy = map(int, hand["point"])
        rect([hx, hy, 1, 1])
        scene["hand"] = [hx, hy]
        if "overlay" in hand:
            fore = img(root, hand["overlay"])
            if fore.getchannel("A").getextrema()[0] > 200:
                raise ValueError("手指前景需要透明 PNG")
            x, y, _, _ = rect([*hand.get("offset", [0, 0]), *fore.size])
        else:
            x, y, w, h = rect(hand["box"])
            foreground = still.crop((x, y, x + w, y + h))
            if "mask" in hand:
                alpha = img(root, hand["mask"]).convert("L").resize((w, h), LZ)
            else:
                # Limit skin selection to the supplied hand box. For low contrast supply a mask.
                arr = np.asarray(foreground).astype("float32")
                q = arr[:, :, 0] - arr[:, :, 2]
                strength = np.clip((q - 7) / 28, 0, 1) * np.clip(
                    (arr[:, :, 0] - 35) / 95, 0, 1
                )
                alpha = Image.fromarray(np.uint8(255 * strength)).filter(
                    ImageFilter.GaussianBlur(0.6)
                )
            fore = foreground.convert("RGBA")
            fore.putalpha(alpha)
        fingers = Image.new("RGBA", SIZE)
        fingers.paste(fore, (x, y))
        fingers.save(public / "fingers.png")
        scene["fingers"] = True
    if config.get("blink") and scene["popout"]:
        spec = config["blink"]
        lx, ly, lw, lh = rect(spec["box"])
        strip = img(root, spec["file"])
        if strip.size != (lw, lh * 11):
            raise ValueError("眼睑图集需要纵向排列的 11 帧")
        strip.save(public / "lids.png")
        scene["blink"] = [lx, ly, lw, lh]
    avatar = img(root, config["avatar"]) if config.get("avatar") else still
    ImageOps.fit(avatar, (540, 540), LZ, centering=(0.5, 0.1)).save(
        public / "avatar.png"
    )
    for kind, size in [("top", (1320, 162)), ("tabs", (1320, 115))]:
        scene[kind] = bool(config.get(kind))
        if scene[kind]:
            img(root, config[kind]).resize(size, LZ).save(public / (kind + ".png"))
    result = Image.new("RGB", (1440, 640), "#0a121e")
    dark = Image.new("RGB", SIZE, "#08121d")
    dark.paste(cut, (0, 0), a)
    for i, layer in enumerate([still, dark, plate]):
        result.paste(layer.resize((480, 640), LZ), (i * 480, 0))
    result.save(preview / "layers.jpg", quality=96)
