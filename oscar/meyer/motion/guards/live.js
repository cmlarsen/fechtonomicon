const P = require('./pose.js');
const { SIZE } = P, NQ = 40, ANKLE = [64, 67];

const mul = (a, b) => [
  a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1],
  a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
  a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3],
  a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2],
];
const conj = (q) => [-q[0], -q[1], -q[2], q[3]];

function log(q) {
  const s = q[3] < 0 ? -1 : 1, l = Math.hypot(q[0], q[1], q[2]), a = 2 * Math.atan2(l, s * q[3]);
  return l < 1e-9 ? [0, 0, 0] : [0, 1, 2].map((i) => (s * q[i] * a) / l);
}

function exp(v) {
  const a = Math.hypot(...v);
  return a < 1e-9 ? [0, 0, 0, 1] : [...v.map((x) => (x / a) * Math.sin(a / 2)), Math.cos(a / 2)];
}

function fade(offset, speed, t, within) {
  if (t >= within) return 0;
  const u = t / within;
  return offset * (1 - u ** 3 * (10 - 15 * u + 6 * u * u)) + speed * within * (u - 6 * u ** 3 + 8 * u ** 4 - 3 * u ** 5);
}

function leave(now, before, dt, clip, fps, within = 0.3) {
  const first = P.sample(clip, 0, fps), foot = now[ANKLE[0] + 2] < now[ANKLE[1] + 2] ? ANKLE[0] : ANKLE[1], x = now[foot] - first[foot], y = now[foot + 1] - first[foot + 1], guard = P.moved(first, x, y), turns = [];
  for (let q = 0; q < NQ; q += 4) {
    const back = conj([...guard.slice(q, q + 4)]), a = log(mul([...now.slice(q, q + 4)], back)), b = log(mul([...before.slice(q, q + 4)], back));
    turns.push(a.map((v, i) => [v, Math.abs(v - b[i]) > 1 ? 0 : (v - b[i]) / dt]));
  }
  return (t) => {
    const o = Float64Array.from(guard);
    turns.forEach((v, i) => mul(exp(v.map(([a, s]) => fade(a, s, t, within))), [...guard.slice(4 * i, 4 * i + 4)]).forEach((r, k) => { o[4 * i + k] = r; }));
    for (let k = NQ; k < SIZE; k++) o[k] = guard[k] + fade(now[k] - guard[k], (now[k] - before[k]) / dt, t, within);
    return P.join(o, guard, P.moved(P.sample(clip, t, fps), x, y));
  };
}

module.exports = { leave };
