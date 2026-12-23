import profile from "./scene.json";
// Coordinates are in the 1320 px screenshot, above the feed's floating controls.
// Empty lines pull the content, collision path and tracking camera up together.
const rows = profile.bio.length;
export const joinShift = Math.max(0, 4 - rows) * 68;
export const headerShift =
  (profile.joined ? joinShift : (6 - rows) * 68) +
  (profile.following || profile.followers ? 0 : 70);
export const postShift = headerShift + (profile.pinned ? 0 : 62);
const compactPhoto = postShift + (5 - profile.post.length) * 63;
export const photo = {
  x: 192,
  y: 2200 - compactPhoto,
  w: 1092,
  h: 1456,
  top: 124,
  faceX: profile.faceX,
};
export const railStart = Math.min(1966 - postShift, photo.y - 12);
export const railHit = Math.min(2015 - postShift, photo.y + 4);
export const bar = photo.y + photo.h + 60;
export const buttons = [219, 448, 677, 906, 1127, 1256];
export const counts = [...profile.counts, "", ""];
export const pi = Math.PI,
  tau = pi * 2;
export const sat = (x) => Math.min(1, Math.max(0, x));
export const lerp = (a, b, p) => a + (b - a) * p;
export const unit = (t, a, b) => sat((t - a) / (b - a));
export const ease = (t, a, b) => {
  const u = unit(t, a, b);
  return u * u * (3 - 2 * u);
};
export const ramp = (t, a, b) => 1 - (1 - unit(t, a, b)) ** 3;
export const bump = (t, c, w) => Math.exp(-(((t - c) / w) ** 2));
export const ring = (t, a, f = 19, d = 7) =>
  t < a ? 0 : Math.sin((t - a) * f) * Math.exp(-(t - a) * d);
export const spring = (t, a, f = 15, d = 7) =>
  t <= a ? 0 : 1 - Math.cos((t - a) * f) * Math.exp(-(t - a) * d);
// Monotone cubic Hermite. Camera and motion paths have independent tangents.
export function curve(t, ks) {
  if (t <= ks[0][0]) return ks[0].slice(1);
  if (t >= ks.at(-1)[0]) return ks.at(-1).slice(1);
  let i = 0;
  while (i < ks.length - 2 && ks[i + 1][0] < t) i++;
  const a = ks[i],
    b = ks[i + 1],
    h = b[0] - a[0],
    u = (t - a[0]) / h;
  const slope = (k, j) => {
    if (!k || k === ks.length - 1) return 0;
    const l = ks[k - 1],
      m = ks[k],
      r = ks[k + 1],
      x = (m[j] - l[j]) / (m[0] - l[0]),
      y = (r[j] - m[j]) / (r[0] - m[0]);
    return x * y <= 0 ? 0 : (2 * x * y) / (x + y);
  };
  return a.slice(1).map((v, j) => {
    const n = j + 1;
    return (
      v +
      (b[n] - v) * u * u * (3 - 2 * u) +
      h * u * (1 - u) * ((1 - u) * slope(i, n) - u * slope(i + 1, n))
    );
  });
}
const Y = bar,
  F = photo.y;
// World-space camera center X / Y, zoom, roll in degrees.
export let homeX = 470;
const framing = [
  [0, 660, 1088, 0.808, 0],
  [0.36, 589, 906, 1.05, -0.8],
  [0.73, 359, 785, 1.91, -2.0],
  [1.06, 216, 879, 2.34, 1.5],
  [1.32, 325, 841, 2.64, 3.0],
  [1.7, 606, 898, 2.42, -2.4],
  [1.92, 731, 850, 2.74, -3.5],
  [2.19, 831, 904, 2.68, -1.4],
  [2.39, 748, 981, 2.0, 1.9],
  [2.67, 344, 1398 - headerShift * 0.75, 1.66, 4.2],
  [2.86, 257, 1591 - headerShift, 2.08, 2.8],
  [3.1, 286, 1708 - headerShift, 2.2, -1.1],
  [3.4, 377, 1798 - postShift, 2.34, -3.3],
  [3.65, 482, 1889 - postShift, 2.52, -0.5],
  [3.94, 323, 1891 - postShift, 2.18, 3.4],
  [4.15, 178, railHit - 25, 2.22, 2.6],
  [4.42, 173, F + 118, 2.16, 0.9],
  [4.76, 167, F + 865, 1.92, -1.8],
  [5.02, 185, Y - 188, 2.26, -2.1],
  [5.25, 209, Y - 81, 2.62, -1.45],
  [5.5, 232, Y - 60, 3.33, 1.5],
  [5.77, 294, Y - 91, 3.05, 1.85],
  [6.11, 448, Y - 33, 3.36, -1.9],
  [6.47, 460, Y - 29, 3.24, -3.4],
  [6.9, 509, Y - 56, 2.96, -1.3],
  [7.19, 646, Y - 102, 2.97, 2.6],
  [7.44, 698, Y - 54, 3.27, 2.2],
  [7.74, 723, Y - 38, 3.72, -1.7],
  [8.05, 760, Y - 53, 3.32, -1.9],
  [8.33, 939, Y - 56, 3.22, 1.3],
  [8.62, 1021, Y - 76, 3.09, 3.5],
  [8.92, 1140, Y - 55, 3.34, 0.2],
  [9.25, 1212, Y - 53, 3.0, -2.1],
  [9.47, 1215, Y - 65, 2.66, -3.2],
  [9.73, 875, Y - 74, 1.68, 3.8],
  [10.04, 243, Y - 43, 2.1, 1.3],
  [10.23, 214, Y - 8, 2.31, -2.7],
  [10.45, 382, Y - 247, 1.76, -4.6],
  [10.595, 626, F + 884, 1.37, -2.2],
  [10.72, 700, F + 769, 1.022, -1.4],
  [10.95, 735, F + 613, 0.887, 0.2],
  [11.27, 734, F + 589, 0.889, 0.7],
  [11.92, 714, F + 364, 0.851, -0.4],
  [12.53, 723, F + 330, 0.921, 0.33],
  [13.28, 721, F + 320, 0.973, 0.65],
  [13.6, 719, F + 342, 0.971, 0.42],
  [13.99, 733, F + 590, 0.9, 0.55],
  [14.25, 552, F + 194, 1.095, -2.05],
  [14.5, 258, 1750 - postShift, 1.39, -3.5],
  [14.82, 380, 940, 1.69, 1.4],
  [15.04, 424, 776, 1.54, 1.3],
  [15.38, 589, 937, 1.02, -0.35],
  [15.66, 660, 1088, 0.81, 0],
  [16, 660, 1088, 0.808, 0],
];
export const camera = (t) => curve(t, framing);
// Time / x / y / height of next arc / rotation. Impacts use ballistic arcs.
// The blue badge launches from the verified name and settles at exactly the same pixel.
const beats = [
  [0, 470, 764, 0, 0],
  [0.37, 470, 764, 201, 0],
  [1.065, 128, 919, 150, -324],
  [1.69, 596, 919, 129, 29],
  [2.19, 847, 919, 86, 357],
  [2.86, 148, 1664 - headerShift, 125, -10],
  [3.26, 275, 1845 - postShift, 104, 130],
  [3.66, 472, 1909 - postShift, 112, 359],
  [4.12, 96, railHit, 0, 7],
  [4.32, 96, F + 23, 0, -9],
  [4.81, 96, Y - 491, 0, 13],
  [5.13, 96, Y - 145, 17, -14],
  [5.36, 219, Y - 36, 95, 13],
  [6.06, 448, Y, 0, 361],
  [6.45, 448, Y, 0, 542],
  [6.87, 448, Y - 2, 132, 722],
  [7.43, 677, Y - 38, 59, 1083],
  [7.89, 743, Y - 31, 78, 1265],
  [8.33, 906, Y - 37, 93, 1440],
  [8.86, 1127, Y - 33, 80, 1640],
  [9.22, 1256, Y - 32, 0, 1803],
  [9.46, 1291, Y - 52, 0, 1773],
  [9.71, 861, Y - 47, 0, 1749],
  [9.996, 184, Y - 54, 0, 1796],
  [10.238, 184, Y + 48, 0, 1796],
  [10.41, 283, Y - 179, 0, 1825],
  [10.54, 539, F + 1035, 0, 1935],
  [10.596, 631, F + 955, 0, 2110],
  [10.797, 653, F + 946, 0, 2164],
  [10.867, 775, F + 804, 0, 2197],
  [10.959, 966, F + 371, 0, 2135],
  [11.06, 1008, F + 74, 9, 2156],
  [11.24, 1068, F - 38, 0, 2172],
  [11.68, 1128, F - 246, 0, 2124],
  [12.07, 1090, F - 347, 0, 2164],
  [12.72, 1053, F - 302, 0, 2152],
  [13.33, 1075, F - 340, 0, 2165],
  [13.72, 1100, F - 257, 0, 2152],
  [14.01, 1091, F + 74, 0, 2186],
  [14.27, 576, F + 24, 0, 2014],
  [14.5, 96, 1702 - postShift, 0, 1820],
  [14.76, 281, 999, 0, 2029],
  [14.965, 470, 764, 0, 2160],
  [16, 470, 764, 0, 2160],
];
export const impacts = [
  0.36, 1.065, 1.69, 2.19, 2.86, 3.26, 3.66, 4.12, 5.36, 6.06, 6.86, 7.43, 7.89,
  8.33, 8.86, 9.22, 10.238, 10.65, 11.06, 14.965,
];
export function badgePos(t) {
  let i = 0;
  while (i < beats.length - 2 && t > beats[i + 1][0]) i++;
  const a = beats[i],
    b = beats[i + 1],
    p = unit(t, a[0], b[0]);
  let [x, y, , r] = curve(t, beats);
  if (a[3]) {
    const u = p * 0.5 + 0.5 * p * p * (3 - 2 * p);
    x = lerp(a[1], b[1], u);
    y = lerp(a[2], b[2], p) - 4 * p * (1 - p) * a[3];
    r = lerp(a[4], b[4], p);
  }
  if (t > 14.965) {
    r += ring(t, 14.965, 31, 13) * 16;
    y += ring(t, 14.965, 32, 14) * 9;
  }
  if (t > 11.3 && t < 14.1) {
    x += 11 * Math.sin(t * 7) * Math.sin(pi * unit(t, 11.3, 14.1));
  }
  const launch = ease(t, 0.2, 0.52) * (1 - ease(t, 14.82, 15.08));
  let s =
    1 +
    0.2 * launch -
    0.32 * ease(t, 6.01, 6.2) * (1 - ease(t, 6.8, 6.98)) +
    0.44 * bump(t, 10.69, 0.15) +
    0.77 * ease(t, 10.72, 11.83) * (1 - ease(t, 13.63, 14.62)) +
    0.095 * bump(t, 15.05, 0.07);
  let squash = 0;
  for (const b of impacts) {
    squash += 0.32 * bump(t, b, 0.053) - 0.146 * bump(t, b + 0.082, 0.055);
  }
  const stretch =
    0.37 * bump(t, 4.76, 0.31) +
    0.18 * bump(t, 10.61, 0.14) +
    0.24 * bump(t, 14.62, 0.12);
  return {
    x,
    y,
    r: (r * pi) / 180,
    sx: s * (1 + squash - 0.25 * stretch),
    sy: s * (1 - squash + stretch),
    launch,
  };
}

// Bind paths once after the fonts have loaded. Match text, not screenshot pixels.
export function bindLayout(x, intro, post) {
  homeX = x;
  const adjust = (track, index, value, y) => {
    const row = track.find((r) => r[0] === index);
    row[1] = value;
    if (y !== undefined) row[2] = y;
  };
  const view = (s, x) => adjust(framing, s, Math.min(1110, Math.max(192, x)));
  const beat = (s, x, y) => adjust(beats, s, x, y);
  for (const s of [0, 0.37, 14.965, 16]) beat(s, x);
  view(0.36, (x + 700) * 0.5);
  view(0.73, (x + intro[0]) * 0.5);
  view(1.06, intro[0] + 64);
  view(1.32, (intro[0] + intro[1]) * 0.5);
  view(1.7, intro[1]);
  view(1.92, (intro[1] + intro[2]) * 0.5);
  view(2.19, intro[2]);
  view(2.39, intro[2] * 0.91);
  view(3.1, post[0]);
  view(3.4, (post[0] + post[1]) * 0.5);
  view(3.65, post[1]);
  view(3.94, (post[1] + 96) * 0.5);
  view(14.82, x * 0.84);
  view(15.04, x - 39);
  view(15.38, (x + 660) * 0.5);
  [1.065, 1.69, 2.19].forEach((s, i) => beat(s, intro[i]));
  beat(3.26, post[0]);
  beat(3.66, post[1], (profile.post.length > 1 ? 1909 : 1845) - postShift);
  if (profile.hand) {
    const [hx, hy] = profile.hand;
    const px = photo.x + hx,
      py = F + hy;
    const sign = px > 880 ? -1 : 1;
    beat(10.41, 184 + (px - 184) * 0.218, Y + (py - Y) * 0.315);
    beat(10.54, px - 103 * sign, py + 85);
    beat(10.596, px - 11 * sign, py + 5);
    beat(10.797, px + 11 * sign, py - 4);
    beat(10.867, px + (1008 - px) * 0.36, py + (F + 74 - py) * 0.17);
    beat(10.959, px + (1008 - px) * 0.889, py + (F + 74 - py) * 0.66);
    adjust(framing, 10.45, 184 + (px - 184) * 0.43, Y + (py - Y) * 0.44);
    adjust(framing, 10.595, px - 16, py - 66);
    adjust(framing, 10.72, (px + 758) / 2, F + Math.min(812, hy * 0.8));
  } else {
    adjust(framing, 10.595, 438, F + 812);
    adjust(framing, 10.72, 561, F + 679);
    // Glide along the outside edge of the portrait when there is no hand contact.
    for (const [s, px, py] of [
      [10.54, 287, 1002],
      [10.596, 305, 866],
      [10.797, 378, 475],
      [10.867, 531, 215],
      [10.959, 821, 104],
    ])
      beat(s, px, F + py);
  }
}
