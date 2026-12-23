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
  bar,
  buttons,
  photo,
} from "./motion";
import { draw, blue, cyan, text, gray, pink, green, base } from "./graphics";
import { page, setup } from "./feed";
import { reactions } from "./actions";
function reveal(c, d, t, assets) {
  const { x: X, y: Y, w: W, h: H } = photo;
  const {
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
  } = d;
  if (t <= 11.01 || t >= 14.206 || !profile.popout) {
    group(0, 0, () => {
      box(X, Y, W, H, 36, "#c4cfe5");
      c.clip();
      c.drawImage(assets.still, X, Y, W, H);
    });
    box(X, Y, W, H, 36, null, "#acb7c033", 1);
    return;
  }
  const front = curve(t, [
    [0, 0],
    [11.01, 0],
    [11.135, -0.048],
    [11.3, 0.11],
    [11.76, 1.035],
    [12.13, 0.978],
    [12.51, 1],
    [13.49, 1.02],
    [13.7, 1.035],
    [14.06, -0.018],
    [14.19, 0],
  ])[0];
  const v = sat(front),
    u = ease(t, 11.05, 11.82) * (1 - ease(t, 13.6, 14.21)),
    light = bump(t, 11.53, 0.26);
  const frameScale = 1 - u * 0.19;
  const w = W * frameScale,
    h = H * frameScale;
  const x = X + W * 0.5 - w * 0.5 - u * 20,
    y = Y + (H - h) * 0.61;
  if (u > 0) {
    c.save();
    c.globalAlpha = u;
    c.fillStyle = g(0, Y - 770, 0, Y - 590, [
      "#050506",
      "#050506",
      "#050506ec",
      "#05050600",
    ]);
    c.fillRect(-440, -292, 2320, Y - 298);
    c.restore();
    glow(712, Y - 102, 894, "#188cee", 0.44 * u);
    glow(744, Y - 140, 650, "#76c6ff", 0.22 * u);
    glow(700, Y + 245, 704, "#1d9bf0", 0.4 * u);
    const angle = t * 0.7;
    for (let i = 0; i < 28; i++) {
      const dy =
        Y - 200 + Math.sin(2.11 * i + angle) * (518 + 130 * Math.sin(i * 0.45));
      const dx = 699 + Math.cos(2.11 * i + angle) * 534;
      group(0, 0, () => {
        c.globalAlpha *= u * (0.55 + 0.35 * Math.sin(i + t * 4));
        if (i % 4 === 0)
          star(dx, dy, 12 + Math.cos(t * 5 + i) * 6, cyan, angle);
        else circ(dx, dy, 2.7 + 2.1 * Math.cos(6 * t + i), "#74ccff");
      });
    }
  }
  const size = 1 + front * (profile.zoom - 1);
  const lift = (profile.hair * profile.zoom + 474) * front;
  const xd = X + (1 - size) * photo.faceX + v * (508 - photo.faceX);
  const yd = Y - lift;
  // The studio wall recedes. The silhouette shadow separates before the subject exits the frame.
  group(0, 0, () => {
    box(x, y, w, h, 36, "#c4cfe5");
    c.clip();
    c.drawImage(assets.plate, x - 55 * v, y - 12 * v, w + 133 * v, h + 80 * v);
    c.fillStyle = "rgba(0,28,77," + 0.34 * u + ")";
    c.fillRect(x, y, w, h);
    c.globalAlpha = 0.34 * u;
    c.drawImage(
      assets.shadow,
      xd + 64 + 55 * v,
      yd + 25 + 61 * v,
      W * size,
      H * size,
    );
  });
  box(
    x,
    y,
    w,
    h,
    36,
    null,
    "rgba(159,222,255," + (0.18 + 0.82 * u) + ")",
    2 + 6 * u,
  );
  if (t > 11 && t < 14.2) {
    const k = bump(t, 11.45, 0.16);
    glow(733, y, 664, "#58b8ff", k * 0.8);
    glow(704, y, 510, "#e0fcff", k * 0.56);
  }
  group(0, 0, () => {
    // Permit upper and side occlusion; only the bottom corners continue to crop the jacket.
    c.beginPath();
    c.moveTo(-300, -500);
    c.lineTo(1850, -500);
    c.lineTo(1850, y + h - 68);
    c.lineTo(x + w, y + h - 68);
    c.arcTo(x + w, y + h, x + w - 50, y + h, 36);
    c.lineTo(x + 36, y + h);
    c.arcTo(x, y + h, x, y + h - 36, 36);
    c.lineTo(x, y + h - 68);
    c.lineTo(-300, y + h - 68);
    c.closePath();
    c.clip();
    group(0, 0, () => {
      if (u > 0.01) {
        c.shadowBlur = (6 + 13 * u) * c.getTransform().a;
        c.shadowColor = "rgba(94,193,255," + 0.67 * u + ")";
        c.shadowOffsetY = -2 * u;
      }
      const ph = H * size;
      const blink = ease(t, 12.42, 12.495) * (1 - ease(t, 12.521, 12.645));
      const tilt = v * (0.022 * Math.sin(4.16 * (t - 11.45)) - 0.012);
      group(
        xd + size * photo.faceX,
        yd + (ph * (profile.hair + 350)) / H,
        () => {
          c.scale(size, ph / H);
          c.translate(-photo.faceX, -profile.hair - 350);
          c.drawImage(assets.cut, 0, 0, W, H);
          if (profile.blink && blink > 0.015) {
            c.shadowColor = "transparent";
            c.shadowBlur = 0;
            const pose = Math.round(10 * blink);
            const [lx, ly, lw, lh] = profile.blink;
            c.drawImage(assets.lids, 0, pose * lh, lw, lh, lx, ly, lw, lh);
          }
        },
        tilt,
      );
    });
    if (v > 0) {
      c.globalAlpha = v;
      c.fillStyle = g(0, y + h - 452, 0, y + h, [
        "#03091400",
        "#03071475",
        "#020915f7",
      ]);
      c.fillRect(-400, y + h - 452, 2200, 461);
    }
  });
  if (u > 0) {
    c.save();
    c.globalAlpha = u;
    c.fillStyle = g(0, y + h - 237, 0, y + h + 4, [
      "#05050600",
      "#050506ef",
      "#050506",
    ]);
    c.fillRect(-200, y + h - 237, 1950, 242);
    c.restore();
    const enter = spring(t, 11.84, 12, 7) * (1 - ease(t, 13.55, 13.85));
    if (enter > 0.004)
      group(
        732,
        Y + 1153 + 62 * (1 - enter),
        () => {
          c.globalAlpha *= sat(enter);
          glow(0, -37, 206, "#020a13", 0.8);
          c.shadowBlur = 12;
          c.shadowColor = "#010914";
          c.shadowOffsetY = 3;
          label(
            profile.handle,
            0,
            profile.role ? -42 : 0,
            77,
            "white",
            700,
            "center",
            "Arial",
            875,
          );
          label(
            profile.role,
            0,
            42,
            42,
            "#a7dfff",
            400,
            "center",
            "PageUI",
            830,
          );
        },
        0,
        0.83 + enter * 0.17,
      );
    burst(1010, Y + 74, t - 11.06, "#fff", 11, 126, 2, 0.65);
    burst(1090, Y - 347, t - 12.01, blue, 10, 119, 2, 0.63);
    burst(370, Y - 285, t - 11.57, cyan, 8, 117, 2, 0.74);
    star(
      395,
      Y - 367,
      (21 + 8 * Math.sin(6 * t)) * u,
      "#bdecff",
      0.24 * Math.sin(9 * t),
    );
  }
}
function exposure(c, t, assets, density) {
  c.resetTransform();
  c.globalAlpha = 1;
  c.fillStyle = base;
  c.fillRect(0, 0, c.canvas.width, c.canvas.height);
  const [x, y, z, r] = camera(t);
  const d = draw(c);
  c.save();
  c.scale(density, density);
  c.translate(540, 960);
  c.rotate((r * pi) / 180);
  c.scale(z, z);
  c.translate(-x, -y);
  c.imageSmoothingEnabled = true;
  c.imageSmoothingQuality = "high";
  page(c, d, t, assets);
  if (y + 1160 / z > photo.y - 4 || t > 10.5) reveal(c, d, t, assets);
  if (y + 1160 / z > bar - 240) reactions(c, d, t);
  d.disk(t);
  // Screen-space overlap comes from the actual front hand in the photo.
  if (profile.hand && t > 10.45 && t < 11.01) {
    const u = ease(t, 10.48, 10.55) * (1 - ease(t, 10.91, 11.01));
    c.globalAlpha = u;
    if (profile.fingers) c.drawImage(assets.fingers, photo.x, photo.y);
    d.burst(
      photo.x + profile.hand[0] + 19,
      photo.y + profile.hand[1] - 13,
      t - 10.802,
      cyan,
      6,
      123,
      2,
      0.36,
    );
  }
  c.restore();
}

let tmp = null;
export function render(c, t, assets, density) {
  setup(c);
  const a = camera(t - 0.006),
    b = camera(t + 0.006);
  const speed =
    Math.hypot(a[0] - b[0], a[1] - b[1]) * a[2] + Math.abs(a[2] - b[2]) * 420;
  if (density < 0.9 || speed < 16) {
    exposure(c, t, assets, density);
    return;
  }
  if (!tmp) {
    tmp = document.createElement("canvas");
    tmp.width = 1080;
    tmp.height = 1920;
  }
  const n = speed > 46 ? 5 : 3,
    dt = 0.0055 * ease(speed, 11, 40);
  c.resetTransform();
  c.save();
  for (let k = 0; k < n; k++) {
    const u = t + dt * (k / (n - 1) - 0.5);
    exposure(tmp.getContext("2d"), u, assets, density);
    c.globalAlpha = 1 / (k + 1);
    c.drawImage(tmp, 0, 0);
  }
  c.restore();
}
