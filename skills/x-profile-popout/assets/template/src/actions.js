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
  counts,
} from "./motion";
import { blue, cyan, text, gray, pink, green, base } from "./graphics";
export function reactions(c, d, t) {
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
  const colors = [blue, green, pink, blue, blue, blue],
    triggers = [5.36, 6.06, 7.43, 8.33, 8.86, 9.22];
  const Y = bar;
  for (let [i, x] of buttons.entries()) {
    let age = t - triggers[i],
      active = i === 2 || age > -0.014;
    const color = active ? colors[i] : gray;
    const bounce = ring(age, 0, 21, 7);
    const s = 1 + 0.32 * bump(age, 0.17, 0.162) + 0.13 * bounce;
    const press = 0.32 * bump(age, 0.015, 0.059);
    const light = bump(age, 0.156, 0.293);
    glow(x, Y, 79, color, 0.23 * light);
    if (age > 0 && age < 0.72) {
      c.save();
      c.globalAlpha *= 1 - ease(age, 0, 0.6);
      circ(x, Y, 25 + 45 * ramp(age, 0, 0.63), null, color, 1.3);
      c.restore();
    }
    if (i !== 1)
      burst(x, Y, age, color, 8, i === 2 ? 87 : 73, i === 2 ? 2 : 0, 0.5);
    if (counts[i]) {
      const orbit =
        i === 1 ? ease(age, -0.06, 0.16) * (1 - ease(age, 0.71, 0.96)) : 0;
      const push =
        i === 2
          ? 11 * bump(age, 0.16, 0.143)
          : i === 0
            ? 6 * bump(age, 0.13, 0.115)
            : 0;
      let dx = 0;
      const step = Math.min(23.4, (i === 1 ? 86 : 129) / counts[i].length);
      const points = Math.min(41, 1.75 * step);
      for (let ch of counts[i]) {
        const contact = i === 2 && dx > 0 ? 0.465 : 0.055 + dx / 303;
        group(
          x + 39 + dx + 73 * orbit + push,
          Y -
            12 * ring(age, contact, 22, 6) +
            18 * (i === 2 && dx > 0 ? bump(age, 0.47, 0.079) : 0),
          () => {
            label(ch, 0, 0, points, color, 400, "left", "Arial", step);
          },
        );
        dx += step;
      }
    }
    group(
      x,
      Y + 4 * press,
      () => {
        switch (i) {
          case 0: {
            bez(
              [
                [-7, 16],
                [-24, 12, -23, -18, -1, -19],
                [22, -20, 23, 6, 9, 14],
                [3, 18, -7, 23],
                [-7, 16],
              ],
              color,
              3.6,
            );
            if (active)
              for (let j = 0; j < 3; j++) {
                const a = age - j * 0.052;
                circ(
                  (j - 1) * 8,
                  -1.4 - 4 * ring(a, 0, 24, 6),
                  2.55 * spring(a, 0, 18, 12),
                  color,
                );
              }
            break;
          }
          case 1: {
            const k = ease(age, -0.03, 0.79),
              bounce = ring(age, 0.77, 17, 7);
            const e = ease(age, -0.025, 0.22) * (1 - ease(age, 0.68, 0.9));
            group(
              0,
              0,
              () => {
                if (age > -0.02 && age < 1.25)
                  for (let j of [0, pi])
                    group(
                      0,
                      0,
                      () => {
                        c.beginPath();
                        c.arc(0, 0, 30, 0.02, 0.97);
                        c.globalAlpha *= 0.62 * e;
                        stroke(color, 1.2);
                        circ(30, 0, 1.4, green);
                        c.beginPath();
                        c.arc(0, 0, 33, 0.21, 1.38);
                        stroke(color, 1.0);
                      },
                      j,
                    );
                for (let a of [0, pi])
                  group(
                    0,
                    0,
                    () => {
                      bez(
                        [
                          [-23, -9],
                          [-15, -17],
                          [-7, -9],
                        ],
                        color,
                        3.65,
                      );
                      bez(
                        [
                          [-15, -15],
                          [-15, 9],
                          [-15, 15, -9, 15],
                          [4, 15],
                        ],
                        color,
                        3.65,
                      );
                    },
                    a,
                  );
              },
              k * tau + 0.23 * bounce,
              1 + 1.49 * e,
            );
            break;
          }
          case 2: {
            heart(0, 0, 22, color, true, 0.13 * bounce);
            if (age > 0.035 && age < 1.3)
              heart(-4, -6, 6, "#ff9fbb", true, -0.2);
            break;
          }
          case 3:
            for (let j = 0; j < 4; j++) {
              const h = [19, 42, 27, 34][j];
              const wave = active ? ring(age, 0.024 * j, 14, 4) : 0;
              line(
                -16 + j * 11,
                19,
                -16 + j * 11,
                19 - h * (1 + 0.53 * wave),
                color,
                5,
              );
            }
            break;
          case 4:
            bez(
              [
                [-15, -21],
                [15, -21],
                [15, 20],
                [0, 10],
                [-15, 20],
                [-15, -21],
              ],
              color,
              3.6,
              active ? color : null,
            );
            break;
          case 5: {
            const p = ease(age, -0.08, 0.155) * (1 - ease(age, 0.15, 0.57));
            c.save();
            c.globalAlpha *= 1 - p;
            bez(
              [
                [-21, 3],
                [-21, 16],
                [-21, 20, -15, 20],
                [14, 20],
                [21, 20, 21, 15],
                [21, 3],
              ],
              color,
              3.5,
            );
            line(0, -20, 0, 9, color, 3.7);
            bez(
              [
                [-10, -10],
                [0, -21],
                [10, -10],
              ],
              color,
              3.7,
            );
            c.restore();
            if (p > 0.01) {
              c.save();
              c.globalAlpha *= p;
              group(
                -28,
                0,
                () => {
                  bez(
                    [
                      [-3, -45],
                      [-57, 0, -3, 45],
                    ],
                    blue,
                    4.5,
                  );
                  bez(
                    [
                      [-3, -45],
                      [40, 0],
                      [-3, 45],
                    ],
                    cyan,
                    2.6,
                  );
                  circ(-3, -45, 5, blue);
                  circ(-3, 45, 5, blue);
                  line(34, 0, -70, 0, blue, 4.3);
                  bez(
                    [
                      [-57, -13],
                      [-70, 0],
                      [-57, 13],
                    ],
                    blue,
                    4.5,
                  );
                },
                0.18 * (p - 1),
                p,
              );
              c.restore();
            }
            break;
          }
        }
      },
      0.18 * bounce,
      s * (1 + press),
      s * (1 - press),
    );
  }
  for (let j = 0; j < 11; j++) {
    const age = t - (j < 4 ? 7.46 + j * 0.026 : 7.89 + (j - 4) * 0.033),
      p = age / 0.79;
    if (p >= 1 || p <= 0) continue;
    const x = (j < 4 ? 677 : 743) + Math.sin(9.7 * j + 0.71) * (41 + 114 * p);
    const y = Y - 16 - (160 + 92 * Math.sin(1.2 * j)) * p + 61 * p * p;
    const r = (j % 4 === 0 ? 15 : 9) * Math.sin(pi * p) ** 0.55;
    group(0, 0, () => {
      c.globalAlpha *= 1 - ease(p, 0.58, 1);
      if (j % 3 === 1) star(x, y, r, "#ff74ba", p * 3);
      else
        heart(
          x,
          y,
          r,
          j % 2 === 0 ? pink : "#ff73aa",
          true,
          Math.sin(p * 5 + j) * 0.65,
        );
    });
  }
  line(0, Y + 59, 1320, Y + 59, "#24272a", 2);
}
