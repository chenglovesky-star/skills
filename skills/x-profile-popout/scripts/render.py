"""Render an editable project, inspect locally, and generate portable outputs."""

import argparse, json, os, shutil, subprocess, zipfile
from pathlib import Path
import cv2
import numpy as np


def call(args, quiet=False):
    print("+", *args, flush=True)
    x = subprocess.run(
        args, check=True, stdout=subprocess.PIPE if quiet else None, text=True
    )
    return x.stdout


def probe(path, w, fps, frames):
    result = json.loads(
        call(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)], True
        )
    )
    video = next(x for x in result["streams"] if x["codec_type"] == "video")
    audio = next(x for x in result["streams"] if x["codec_type"] == "audio")
    n, d = map(int, video["avg_frame_rate"].split("/"))
    if (
        (video["width"], video["height"]) != (w, w * 16 // 9)
        or n / d != fps
        or int(video["nb_frames"]) != frames
        or abs(float(audio["duration"]) - frames / fps) > 0.065
    ):
        raise RuntimeError("请检查分辨率、帧数和声音时长 " + str(path))
    call(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-f",
            "null",
            "-",
        ]
    )


def sheet(path, fps, output):
    cap = cv2.VideoCapture(str(path))
    times = [
        0,
        1.13,
        2.15,
        3.35,
        4.54,
        5.56,
        6.35,
        7.69,
        8.49,
        9.41,
        10.7,
        11.04,
        11.5,
        12.24,
        13.24,
        15.91,
    ]
    need = {round(t * fps): t for t in times}
    frames = []
    for i in range(max(need) + 1):
        if not cap.grab():
            raise RuntimeError("读取视频失败")
        if i not in need:
            continue
        ok, im = cap.retrieve()
        if not ok:
            raise RuntimeError("缺少关键帧")
        im = cv2.resize(im, (216, 384), interpolation=cv2.INTER_AREA)
        cv2.putText(
            im,
            str(need[i]),
            (4, 378),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.405,
            (20, 215, 250),
            1,
            cv2.LINE_AA,
        )
        frames.append(im)
    cap.release()
    preview = np.vstack([np.hstack(frames[i : i + 4]) for i in range(0, 16, 4)])
    if not cv2.imwrite(str(output), preview, [1, 95]):
        raise OSError(output)


def project_zip(directory):
    sources = [Path(p) for p in ["package.json", "package-lock.json", "tsconfig.json"]]
    for folder in ["src", "public", "tools"]:
        sources.extend(
            x
            for x in Path(folder).rglob("*")
            if x.is_file() and not x.is_symlink() and not x.name.startswith(".")
        )
    path = directory / "project.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sources:
            z.write(f, Path("project") / f)
    with zipfile.ZipFile(path) as z:
        if z.testzip():
            raise RuntimeError("工程压缩包校验失败")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path)
    ap.add_argument("--draft", action="store_true", help="432 × 768 at 20 fps")
    ap.add_argument(
        "--export-only",
        action="store_true",
        help="check and package an existing render",
    )
    ap.add_argument("--no-zip", action="store_true")
    opt = ap.parse_args()
    project = opt.project.expanduser().resolve()
    if not (project / "src" / "scene.json").is_file():
        ap.error("请选择 create.py 生成的工程")
    os.chdir(project)
    draft = opt.draft
    for cmd in ("ffmpeg", "ffprobe"):
        if not shutil.which(cmd):
            ap.error("请安装 " + cmd)
    if not opt.export_only:
        if not Path("node_modules/@remotion/cli/remotion-cli.js").is_file():
            call(["npm", "ci", "--no-audit", "--no-fund", "--prefer-offline"])
        call(["node", "tools/render.cjs"] + (["--draft"] if draft else []))
    path = Path("preview/draft.mp4" if draft else "preview/render.mp4")
    fps = 20 if draft else 60
    probe(path, 432 if draft else 1080, fps, fps * 16)
    ff = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    if draft:
        sheet(path, fps, "preview/check.jpg")
        print("样片已校验", project / path)
        return
    folder = Path("exports")
    folder.mkdir(exist_ok=True)
    call(
        ff
        + [
            "-i",
            str(path),
            "-map",
            "0:v",
            "-map",
            "0:a",
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            "exports/profile.mp4",
        ]
    )
    call(
        ff
        + [
            "-ss",
            "9.95",
            "-i",
            str(path),
            "-t",
            "4.15",
            "-af",
            "afade=t=in:d=0.035,afade=t=out:st=3.93:d=0.22",
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "224k",
            "-movflags",
            "+faststart",
            "exports/popout.mp4",
        ]
    )
    call(
        ff
        + [
            "-ss",
            "12.27",
            "-i",
            str(path),
            "-frames:v",
            "1",
            "-q:v",
            "1",
            "exports/cover.jpg",
        ]
    )
    probe(folder / "profile.mp4", 1080, 60, 960)
    probe(folder / "popout.mp4", 1080, 60, 249)
    sheet(folder / "profile.mp4", fps, folder / "check.jpg")
    if not opt.no_zip:
        project_zip(folder)
    print("成片已校验", project / folder)


if __name__ == "__main__":
    main()
