import profile from "./scene.json";
import {
  pi,
  tau,
  lerp,
  sat,
  ease,
  unit,
  ramp,
  ring,
  bump,
  curve,
  spring,
  camera,
  badgePos,
  impacts,
  homeX,
  bar,
  buttons,
  photo,
} from "./motion";
export const blue = "#1d9bf0",
  cyan = "#68d5ff",
  text = "#e8eaed",
  gray = "#8a929b",
  pink = "#fb2879",
  green = "#00c989",
  base = "#050506";
export const draw = (c) => {
  const group = (x, y, fn, r = 0, sx = 1, sy = sx) => {
    c.save();
    c.translate(x, y);
    c.rotate(r);
    c.scale(sx, sy);
    fn();
    c.restore();
  };
  const stroke = (color, width) => {
    c.strokeStyle = color;
    c.lineWidth = width;
    c.lineCap = "round";
    c.lineJoin = "round";
    c.stroke();
  };
  const fill = (color) => {
    c.fillStyle = color;
    c.fill();
  };
  const box = (x, y, w, h, rad, color, edge, width = 2) => {
    c.beginPath();
    c.roundRect(x, y, w, h, rad);
    if (color) fill(color);
    if (edge) stroke(edge, width);
  };
  const circ = (x, y, r, color, edge, w = 1) => {
    if (r <= 0) return;
    c.beginPath();
    c.arc(x, y, r, 0, tau);
    if (color) fill(color);
    if (edge) stroke(edge, w);
  };
  const line = (x, y, xx, yy, color, w) => {
    c.beginPath();
    c.moveTo(x, y);
    c.lineTo(xx, yy);
    stroke(color, w);
  };
  const bez = (coords, col, w, f) => {
    c.beginPath();
    c.moveTo(...coords[0]);
    for (let i = 1; i < coords.length; i++) {
      const pts = coords[i];
      if (pts.length === 2) c.lineTo(...pts);
      else if (pts.length === 4) c.quadraticCurveTo(...pts);
      else c.bezierCurveTo(...pts);
    }
    if (f) fill(f);
    if (col) stroke(col, w);
  };
  const label = (
    str,
    x,
    y,
    size,
    col = text,
    bold = 400,
    align = "left",
    family = "PageUI",
    maximum = 9999,
  ) => {
    c.fillStyle = col;
    c.font = bold + " " + size + "px " + family;
    c.textAlign = align;
    c.textBaseline = "middle";
    c.fillText(str, x, y, maximum);
    return c.measureText(str).width;
  };
  const g = (x, y, xx, yy, stops) => {
    const a = c.createLinearGradient(x, y, xx, yy);
    stops.forEach((v, i) => a.addColorStop(i / (stops.length - 1), v));
    return a;
  };
  const glow = (x, y, r, col, alpha = 1) => {
    if (alpha < 0.01 || r < 1) return;
    const h = c.createRadialGradient(x, y, 0, x, y, r);
    h.addColorStop(0, col);
    h.addColorStop(1, col + "00");
    c.save();
    c.globalAlpha *= sat(alpha);
    c.fillStyle = h;
    c.fillRect(x - r, y - r, r * 2, r * 2);
    c.restore();
  };
  const star = (x, y, r, color, angle = 0) =>
    group(
      x,
      y,
      () => {
        bez(
          [
            [0, -r],
            [r * 0.11, -r * 0.14, r, 0],
            [r * 0.1, r * 0.17, 0, r],
            [-r * 0.12, r * 0.13, -r, 0],
            [-r * 0.14, -r * 0.12, 0, -r],
          ],
          null,
          0,
          color,
        );
      },
      angle,
    );
  const burst = (x, y, age, col, n = 8, R = 65, mode = 0, duration = 0.46) => {
    if (age < 0 || age > duration) return;
    const s = unit(age, 0, duration),
      v = 1 - (1 - s) ** 3;
    for (let j = 0; j < n; j++) {
      const angle = (tau * j) / n + 0.21 + 0.2 * Math.sin(j * 19.73),
        k = (0.84 + 0.19 * Math.cos(j * 89.1)) * R;
      const r = 22 + (k - 22) * v;
      const len = Math.sin(pi * s ** 0.6);
      group(
        x + Math.cos(angle) * r,
        y + Math.sin(angle) * r,
        () => {
          c.globalAlpha *= sat(2.4 - 2.45 * s);
          if ((mode === 2 && j % 3 === 0) || mode === 1)
            star(0, 0, len * R * 0.125, col, angle + s);
          else if (j % 3 === 0) circ(0, 0, len * R * 0.052, null, col, 1.8);
          else
            line(
              -R * 0.19 * len,
              0,
              R * 0.05 * len,
              0,
              col,
              R * 0.043 * len + 0.1,
            );
        },
        angle,
      );
    }
  };
  const heart = (x, y, r, col, active = true, spin = 0) =>
    group(
      x,
      y,
      () => {
        bez(
          [
            [0, 19],
            [-31, -1, -20, -26, -5, -16],
            [-2, -14, 0, -10],
            [3, -15, 6, -16],
            [21, -26, 30, 0, 0, 19],
          ],
          active ? null : col,
          3.4,
          active ? col : null,
        );
      },
      spin,
      r / 20,
    );
  const avatar = (img, x, y, r) =>
    group(x, y, () => {
      c.beginPath();
      c.arc(0, 0, r, 0, tau);
      c.clip();
      c.drawImage(img, -r, -r, r * 2, r * 2);
    });
  // Raised and bevelled rosette. Eleven convex petals remain legible at feed size.
  const medalPath = () => {
    const a = pi / 11;
    c.beginPath();
    for (let j = 0; j < 11; j++) {
      const d = 2 * j * a - pi * 0.5;
      if (j === 0) c.moveTo(Math.cos(d - a) * 24, Math.sin(d - a) * 24);
      c.quadraticCurveTo(
        30.55 * Math.cos(d),
        30.55 * Math.sin(d),
        24 * Math.cos(d + a),
        24 * Math.sin(d + a),
      );
    }
    c.closePath();
  };
  const medal = (lift = 1, time = 0) => {
    if (lift > 0.005) {
      group(0, 2.6 * lift, () => {
        medalPath();
        stroke("#5a9dcd", 3.4 * lift);
        fill("#cdeaff");
      });
      medalPath();
      stroke("#d9f4ff", 3.1 * lift);
    }
    medalPath();
    fill(
      lift < 0.003
        ? blue
        : g(-11, -26, 13, 28, ["#42caff", "#19a6fa", "#0782e9"]),
    );
    c.save();
    c.clip();
    const flare = unit(time, 11.56, 12.07) + unit(time, 12.72, 13.19) - 1;
    if (time > 11.56 && time < 13.19) {
      const x = (flare < 0 ? flare + 0.5 : flare - 0.5) * 91;
      c.fillStyle = g(x - 16, -7, x + 15, 7, [
        "#ffffff00",
        "#ffffff46",
        "#ffffff00",
      ]);
      c.fillRect(-31, -31, 62, 62);
    }
    c.restore();
    if (!profile.verified) {
      star(0, 0, 17, "#fff");
      return;
    }
    const k = Math.round(6 + 249 * lift);
    bez(
      [
        [-11, 0],
        [-3, 8.1],
        [11.7, -8.5],
      ],
      "rgb(" + k + "," + k + "," + k + ")",
      5.4,
    );
  };
  const disk = (t) => {
    const b = badgePos(t);
    if (b.launch > 0) {
      const span =
        0.079 +
        0.103 * bump(t, 4.81, 0.48) +
        0.074 * bump(t, 10.63, 0.33) +
        0.061 * bump(t, 14.57, 0.33);
      const v = badgePos(t - span),
        dist = Math.hypot(v.x - b.x, v.y - b.y);
      const travel = sat((dist - 28) / 90);
      if (travel > 0)
        group(0, 0, () => {
          for (let j = 0; j < 3; j++) {
            const prev = [];
            for (let i = 0; i < 18; i++)
              prev.push(badgePos(t - (span * i) / 17));
            c.beginPath();
            for (let side of [-1, 1])
              for (let m = 0; m < 18; m++) {
                const i = side === 1 ? 17 - m : m,
                  pt = prev[i],
                  f = prev[Math.max(i - 1, 0)],
                  a = prev[Math.min(i + 1, 17)];
                const r = Math.atan2(a.y - f.y, a.x - f.x) + pi / 2;
                const w =
                  j === 0
                    ? 23 * side * (1 - i / 17) ** 0.93
                    : (j === 1 ? 32 : -39) + side * 1.5 * (1 - i / 17);
                c.lineTo(pt.x + w * Math.cos(r), pt.y + w * Math.sin(r));
              }
            c.closePath();
            c.globalAlpha = travel * b.launch * (j ? 0.65 : 0.82);
            fill(
              g(v.x, v.y, b.x, b.y, ["#1da1f200", "#208df060", "#68dbffcf"]),
            );
          }
        });
      group(
        b.x,
        b.y + 8,
        () => {
          glow(0, 0, 64, "#008cfe", 0.23 * b.launch);
          c.save();
          c.shadowBlur = 15;
          c.shadowColor = "#000d";
          c.shadowOffsetY = 7;
          medalPath();
          fill("#06121c");
          c.restore();
        },
        0,
        b.sx * 0.94,
        b.sy * 0.94,
      );
    }
    group(
      b.x,
      b.y,
      () => {
        c.rotate(b.r);
        medal(b.launch, t);
      },
      0,
      b.sx,
      b.sy,
    );
    burst(homeX, 764, t - 0.38, cyan, 8, 71);
    burst(homeX, 764, t - 14.965, blue, 12, 107, 2, 0.63);
  };
  return {
    group,
    stroke,
    fill,
    box,
    circ,
    line,
    bez,
    label,
    g,
    glow,
    star,
    burst,
    heart,
    avatar,
    medal,
    disk,
  };
};
