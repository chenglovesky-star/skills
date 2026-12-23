import {
  lerp,
  ease,
  spring,
  ring,
  badgePos,
  bar,
  bindLayout,
  joinShift,
  headerShift,
  postShift,
  railStart,
  railHit,
} from "./motion";
import { blue, cyan, gray, text, base } from "./graphics";
import p from "./scene.json";
let ui;
const family = 'PageUI, "PingFang SC", "Noto Sans CJK SC", sans-serif';
function width(c, str, sz, bold = 400) {
  c.font = bold + " " + sz + "px " + family;
  return c.measureText(str).width;
}
function bounceLine(c, str, pt, x, y, max, targets, times) {
  const glyphs = Array.from(
    new Intl.Segmenter(undefined, { granularity: "grapheme" }).segment(str),
    (o) => o.segment,
  );
  const widths = glyphs.map((ch) => width(c, ch, pt));
  const w = widths.reduce((a, b) => a + b, 0);
  const scale = Math.min(1, max / Math.max(1, w));
  const points = targets.map((f) => x + scale * w * f);
  let left = x;
  const letters = glyphs.map((ch, j) => {
    const size = widths[j] * scale;
    const mid = left + size / 2;
    left += size;
    const score = points.map((k) => Math.abs(mid - k));
    const ix = score.indexOf(Math.min(...score));
    return {
      ch,
      mid,
      size,
      tick:
        score[ix] < pt * 2.2 ? times[ix] + (mid - points[ix]) * 0.00032 : -1,
    };
  });
  return { letters, points, y, times, pt, scale };
}
export function setup(c) {
  if (ui) return;
  const name = Math.min(1050, width(c, p.name, 63, 700));
  const author = Math.min(476, width(c, p.name, 46, 700));
  const a = bounceLine(
    c,
    p.bio[0],
    44,
    36,
    953,
    1226,
    [0.095, 0.61, 0.89],
    [1.065, 1.69, 2.19],
  );
  const b = bounceLine(
    c,
    p.post[0],
    47,
    192,
    1893,
    1080,
    p.post.length > 1 ? [0.096] : [0.12, 0.74],
    p.post.length > 1 ? [3.26] : [3.26, 3.66],
  );
  const d = bounceLine(
    c,
    p.post[1] || "",
    47,
    192,
    1957,
    1080,
    [0.295],
    [3.66],
  );
  ui = { name, author, a, b, d };
  bindLayout(35 + name + 46, a.points, [
    b.points[0],
    b.points[1] ?? d.points[0],
  ]);
}
export function page(c, d, t, assets) {
  const { group, box, circ, line, bez, label, g, burst, star, avatar, medal } =
    d;
  const fadeBack = ease(t, 11, 11.55) * (1 - ease(t, 13.6, 14.2));
  const type = (s, x, y, pt, max, weight = 400, col = text) =>
    label(s, x, y, pt, col, weight, "left", family, max);
  function touch(row) {
    for (const { mid, size, ch, tick } of row.letters) {
      const age = t - tick;
      const k = tick < 0 ? 0 : ring(age, 0, 22, 5.4);
      const hot = tick >= 0 && age >= -0.03 && age < 0.85;
      group(
        mid,
        row.y + k * 18,
        () =>
          label(
            ch,
            0,
            0,
            row.pt,
            hot ? blue : text,
            400,
            "center",
            family,
            size + 0.1,
          ),
        k * 0.25,
        1 + 0.17 * k,
        1 + 0.27 * k,
      );
    }
    row.points.forEach((x, i) =>
      burst(x, row.y - 17, t - row.times[i], blue, 7, 74),
    );
  }
  c.fillStyle = g(0, -25, 0, 440, ["#191c1e", "#23272a", "#2f3234"]);
  c.fillRect(-1500, -1500, 4300, 1940);
  if (p.top) c.drawImage(assets.top, 0, 133, 1320, 162);
  else {
    for (let x of [108, 1030, 1212]) circ(x, 205, 60, "#101315");
    line(83, 205, 132, 205, text, 7);
    bez(
      [
        [105, 183],
        [83, 205],
        [105, 227],
      ],
      text,
      7,
    );
    for (let x of [1007, 1030, 1053]) circ(x, 205, 6, text);
    circ(1207, 201, 20, null, text, 7);
    line(1223, 217, 1237, 232, text, 7);
  }
  circ(156, 524, 132, base);
  avatar(assets.avatar, 156, 524, 120);
  group(
    35,
    763,
    () => type(p.name, 0, 0, 63, ui.name, 700),
    0,
    1 + 0.047 * ring(t, 14.98, 24, 9),
  );
  label(
    p.handle,
    36,
    843,
    46,
    t > 15 ? blue : gray,
    400,
    "left",
    "Arial",
    1190,
  );
  touch(ui.a);
  const more = p.bio.length > 4 ? ease(t, 2.35, 2.68) : 0;
  p.bio.slice(1).forEach((s, k) =>
    group(0, 0, () => {
      if (k >= 3) c.globalAlpha *= more;
      type(
        s,
        36,
        1022 + 68 * k,
        44,
        k === 2 && p.bio.length > 4 ? 975 : 1220,
        k === 4 ? 700 : 400,
      );
      if (k === 2 && p.bio.length > 4) {
        c.globalAlpha *= 1 - more;
        type(
          "… 显示更多",
          47 + Math.min(975, width(c, s, 44)),
          1158,
          44,
          242,
          400,
          blue,
        );
      }
    }),
  );
  if (p.joined && more < 1)
    group(0, 0, () => {
      c.globalAlpha *= 1 - more;
      c.translate(0, -joinShift);
      box(44, 1240, 36, 36, 5, null, gray, 3);
      line(45, 1251, 79, 1251, gray, 3);
      for (let x of [53, 71]) line(x, 1236, x, 1245, gray, 3);
      type(p.joined, 99, 1259, 43, 1050, 400, gray);
    });
  c.save();
  c.translate(0, -headerShift);
  let cursor = 36;
  for (const [n, s] of [
    [p.following, "正在关注"],
    [p.followers, "关注者"],
  ]) {
    if (!n) continue;
    const w = label(n, cursor, 1363, 43, text, 700, "left", "Arial", 226);
    cursor += Math.min(226, w) + 16;
    cursor += type(s, cursor, 1363, 43, 174, 400, gray) + 42;
  }
  const final = ease(t, 14.8, 15.42);
  box(36, 1426, 606, 120, 70, null, "#373a3d", 3);
  label("分享", 339, 1485, 49, text, 700, "center", family);
  group(
    978,
    1486,
    () => {
      box(-306, -60, 612, 120, 65, final > 0.4 ? blue : "#efeff0");
      label(
        p.cta,
        0,
        0,
        50,
        final > 0.4 ? "white" : "#070809",
        700,
        "center",
        family,
        520,
      );
    },
    0,
    1 + 0.096 * ring(t, 15.28, 18, 7),
  );
  if (p.tabs) c.drawImage(assets.tabs, 0, 1565, 1320, 115);
  else {
    label("帖子", 137, 1620, 50, text, 700, "center", family);
    for (const [k, s] of ["回复", "媒体", "文章", "喜欢"].entries())
      label(s, 414 + 247 * k, 1620, 41, gray, 400, "center", family);
  }
  box(0, 1686, 1320, 2, 0, "#1c2024");
  const action = ring(t, 2.86, 23, 6);
  bez(
    [
      [1, 1689],
      [66, 1689, 148, 1689 + action * 46],
      [258, 1689, 329, 1689],
    ],
    t > 2.83 ? blue : "#eee",
    6,
  );
  burst(153, 1682, t - 2.86, blue, 8, 78, 2);
  c.save();
  c.translate(0, headerShift - postShift);
  c.globalAlpha *= 1 - 0.87 * fadeBack;
  if (p.pinned) {
    group(148, 1752, () => {
      box(-11, -19, 22, 28, 4, gray);
      box(-17, 1, 34, 9, 4, gray);
      line(0, 10, 0, 23, gray, 3);
    });
    type("已置顶", 192, 1751, 40, 620, 700, gray);
  }
  avatar(assets.avatar, 96, 1874, 72);
  type(p.name, 192, 1829, 46, ui.author, 700);
  if (p.verified) group(192 + ui.author + 34, 1830, () => medal(0), 0, 0.76);
  const dx = 192 + ui.author + (p.verified ? 70 : 18);
  type(
    [p.handle, p.date].filter(Boolean).join(" · "),
    dx,
    1831,
    44,
    1210 - dx,
    400,
    gray,
  );
  for (let i = 0; i < 3; i++) circ(1258, 1814 + i * 15, 4.4, gray);
  touch(ui.b);
  if (p.post.length > 1) touch(ui.d);
  p.post
    .slice(2)
    .forEach((s, k) =>
      type(
        s,
        192,
        2020 + k * 63,
        46,
        1080,
        400,
        s.startsWith("#") ? blue : text,
      ),
    );
  c.restore();
  c.restore();
  const yend = bar - 55;

  const threadVis = ease(t, 3.5, 3.93) * (1 - ease(t, 11.2, 11.85));
  group(0, 0, () => {
    c.globalAlpha *= threadVis;

    line(96, railStart, 96, yend - 15, "#343d46", 5.4);
    const stop =
      t < 4.12
        ? lerp(railStart, railHit, ease(t, 4.04, 4.12))
        : t < 5.13
          ? badgePos(t).y
          : lerp(bar - 145, yend - 15, ease(t, 5.13, 5.28));
    line(96, railStart, 96, stop, "#238cd9", 4);
    for (let i = 0; i < 5; i++) {
      const trig = [4.15, 4.49, 4.67, 4.81, 4.99][i];
      const y = badgePos(trig).y;
      const hit = t > trig;
      circ(96, y, hit ? 8.5 : 11, hit ? blue : base, blue, hit ? 1 : 3);
      burst(96, y, t - trig, cyan, 6, 43, 0, 0.36);
    }
    circ(96, yend - 15, 13, blue);
    if (t > 9.52) {
      const a = ease(t, 9.52, 9.9) * (1 - ease(t, 10.405, 10.75));
      c.globalAlpha *= a;
      const left = 96,
        right = 302;
      const sl =
        106 * ease(t, 9.953, 10.24) * (1 - ease(t, 10.24, 10.384)) -
        18 * ring(t, 10.38, 34, 12);
      bez(
        [
          [left, yend - 15],
          [184, yend - 15 + sl],
          [right, yend - 15],
        ],
        blue,
        6,
      );
      circ(left, yend - 15, 12, blue);
      circ(right, yend - 15, 12, blue);
      burst(right, yend - 15, t - 10.37, blue, 7, 49);
    }
  });
}
