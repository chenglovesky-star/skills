"""Create a fresh editable Remotion composition from approved data and images."""

import argparse, json, shutil, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
from portrait import layers

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template"


def string(value):
    return "" if value is None else str(value).strip()


def lines(config, key, n):
    a = config[key]
    if isinstance(a, str):
        a = a.splitlines()
    if not isinstance(a, list):
        raise ValueError(f"{key} 应为字符串数组")
    a = [string(s) for s in a if string(s)]
    if not 1 <= len(a) <= n:
        raise ValueError(f"{key} 需要 1 到 {n} 行，文案过长请选取原文片段")
    return a


def scene_data(c):
    scene = {
        k: string(c.get(k))
        for k in (
            "name",
            "handle",
            "role",
            "following",
            "followers",
            "joined",
            "date",
            "cta",
        )
    }
    if not scene["name"] or not scene["handle"].lstrip("@"):
        raise ValueError("需要 name 和 handle")
    scene["handle"] = "@" + scene["handle"].lstrip("@")
    scene["cta"] = scene["cta"] or "关注"
    scene["bio"] = lines(c, "bio", 6)
    scene["post"] = lines(c, "post", 5)
    for field, default in [("verified", False), ("pinned", False), ("popout", True)]:
        scene[field] = c.get(field, default)
        if not isinstance(scene[field], bool):
            raise ValueError(f"{field} 只能用 true 或 false")
    counts = c.get("counts", {})
    keys = ("replies", "reposts", "likes", "views")
    if not isinstance(counts, dict) or set(counts) - set(keys):
        raise ValueError(f"counts 可用键为 {keys}")
    scene["counts"] = [string(counts.get(k)) for k in keys]
    return scene


def fonts(project, scene):
    base = Path.home() / "Library" / "Fonts"
    sources = [base / ("NotoSansCJKsc-" + f + ".otf") for f in ("Regular", "Bold")]
    if not all(x.exists() for x in sources):
        return False
    try:
        from fontTools import subset
    except ImportError:
        return False
    chars = json.dumps(scene, ensure_ascii=False) + "".join(
        chr(i) for i in range(32, 127)
    )
    chars += "".join(f.read_text() for f in (project / "src").glob("*.js*"))
    for weight, path in zip((400, 700), sources):
        subset.main(
            [
                str(path),
                "--text=" + chars,
                "--output-file=" + str(project / "public" / f"{weight}.otf"),
                "--name-IDs=*",
            ]
        )
    return True


def create(config, project, overrides=None):
    if str(config) == "@me":
        config = Path.home() / ".config" / "x-profile-popout" / "default.json"
        if not config.is_file():
            raise ValueError("这台电脑未配置 @me，请从本次提供的资料创建 JSON 配置。")
    config = config.expanduser().resolve()
    project = project.expanduser().absolute()
    if project.exists() or project.is_symlink():
        raise ValueError("工程目录已存在，请改用新目录。已有工程可直接用 render.py。")
    c = json.loads(config.read_text(encoding="utf-8-sig"))
    if overrides:
        edits = json.loads(overrides.read_text(encoding="utf-8-sig"))
        allow = {
            "role",
            "following",
            "followers",
            "bio",
            "post",
            "counts",
            "date",
            "joined",
            "cta",
            "pinned",
        }
        if not isinstance(edits, dict) or set(edits) - allow:
            raise ValueError(
                "补丁只适合文案、按钮与数字。更换账号或照片时请创建独立配置。"
            )
        if "counts" in edits:
            c.setdefault("counts", {}).update(edits.pop("counts"))
        c.update(edits)
    scene = scene_data(c)
    project.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(prefix=".generate-", dir=project.parent) as temp:
        stage = Path(temp) / "project"
        shutil.copytree(
            TEMPLATE,
            stage,
            ignore=shutil.ignore_patterns("node_modules", ".DS_Store", "__pycache__"),
        )
        (stage / "preview").mkdir()
        layers(config.parent, c, scene, stage / "public", stage / "preview")
        scene["fonts"] = fonts(stage, scene)
        (stage / "src" / "scene.json").write_text(
            json.dumps(scene, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
        )
        stage.rename(project)
    print("已生成", project)
    print("请检查", project / "preview/layers.jpg")
    print(
        "图层位置", {k: scene[k] for k in ["hair", "faceX", "zoom", "hand", "popout"]}
    )
    if not scene["fonts"]:
        print("将使用浏览器系统字体，请核对中文显示。")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config", type=Path)
    ap.add_argument("project", type=Path)
    ap.add_argument(
        "--update", type=Path, help="Optional JSON edits for the same account"
    )
    args = ap.parse_args()
    try:
        create(args.config, args.project, args.update)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        ap.error(str(exc))
