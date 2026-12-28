const K = require('../../editor/kin.js');

const QUATS = ['Rpel', 'S0', 'S1', 'S2', 'Rhead', 'Rs', 'clR', 'clL', 'GR', 'GL'];
const VECS = ['pel', 'cross', 'offR', 'offL', 'enR', 'enL', 'kpR', 'kpL', 'anR', 'anL', 'ftR', 'ftL', 'lf'];
const WORLD = ['pel', 'cross', 'anR', 'anL'];
const SIZE = QUATS.length * 4 + VECS.length * 3, NQ = QUATS.length * 4;
const at = (name) => NQ + VECS.indexOf(name) * 3;
const HIP = 0.098, THIGH = 0.425, SHIN = 0.41, UARM = 0.285, FARM = 0.25, SPINE = [0.095, 0.185, 0.275];

const qmul = (a, b) => [
  a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1],
  a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
  a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3],
  a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2],
];
const conj = (q) => [-q[0], -q[1], -q[2], q[3]];

function decode(move) {
  const text = atob(move.data), bytes = Uint8Array.from(text, (c) => c.charCodeAt(0)), ints = new Int16Array(bytes.buffer), f = new Float32Array(ints.length);
  for (let i = 0; i < ints.length; i++) f[i] = i % SIZE < NQ ? ints[i] / 32767 : ints[i] / 5000;
  for (let i = SIZE; i < f.length; i += SIZE)
    for (let q = 0; q < NQ; q += 4) {
      let d = 0;
      for (let k = 0; k < 4; k++) d += f[i + q + k] * f[i - SIZE + q + k];
      if (d < 0) for (let k = 0; k < 4; k++) f[i + q + k] *= -1;
    }
  return f;
}

function sample(f, seconds, fps) {
  const last = f.length / SIZE - 1, x = Math.min(Math.max(seconds * fps, 0), last), i = Math.min(Math.floor(x), last - 1), u = x - i, out = new Float64Array(SIZE);
  const a = Math.max(i - 1, 0) * SIZE, b = i * SIZE, c = (i + 1) * SIZE, d = Math.min(i + 2, last) * SIZE;
  const wa = ((2 - u) * u - 1) * u / 2, wb = ((3 * u - 5) * u * u + 2) / 2, wc = ((4 - 3 * u) * u + 1) * u / 2, wd = (u - 1) * u * u / 2;
  for (let k = 0; k < SIZE; k++) out[k] = wa * f[a + k] + wb * f[b + k] + wc * f[c + k] + wd * f[d + k];
  return tidy(out);
}

function tidy(p) {
  for (let q = 0; q < NQ; q += 4) {
    const l = Math.hypot(p[q], p[q + 1], p[q + 2], p[q + 3]);
    for (let k = 0; k < 4; k++) p[q + k] /= l;
  }
  return p;
}

function moved(p, x, y) {
  const o = Float64Array.from(p);
  WORLD.forEach((name) => { o[at(name)] += x; o[at(name) + 1] += y; });
  return o;
}

function join(before, guard, after) {
  const o = new Float64Array(SIZE);
  for (let q = 0; q < NQ; q += 4) {
    const r = qmul(qmul([...after.slice(q, q + 4)], conj([...guard.slice(q, q + 4)])), [...before.slice(q, q + 4)]);
    for (let k = 0; k < 4; k++) o[q + k] = r[k];
  }
  for (let k = NQ; k < SIZE; k++) o[k] = before[k] + after[k] - guard[k];
  return tidy(o);
}

function bend(S, W, a, b, n) {
  const v = K.sub(W, S), d = K.len(v), u = K.mul(v, 1 / d), e = Math.min(d, (a + b) * 0.9995), c = Math.min(1, Math.max(-1, (a * a + e * e - b * b) / (2 * a * e))), p = K.unit(K.sub(n, K.mul(u, K.dot(n, u))));
  return [K.add(S, K.mul(K.add(K.mul(u, c), K.mul(p, Math.sqrt(1 - c * c))), a)), p];
}

function skeleton(p, weapon = 'feder') {
  const M = {}, V = {}, r = {}, messer = weapon === 'messer';
  const blade = messer ? 0.75 : K.BLADE, pommel = messer ? 0.175 : K.POMMEL;
  QUATS.forEach((name, i) => { M[name] = K.fromQuat([...p.slice(i * 4, i * 4 + 4)]); });
  VECS.forEach((name, i) => { V[name] = [...p.slice(NQ + i * 3, NQ + i * 3 + 3)]; });
  r.Rpel = M.Rpel; r.pel = V.pel; r.Rsp = []; r.Jsp = [];
  let R = M.Rpel, q = V.pel, prev = 0;
  SPINE.forEach((z, i) => { q = K.add(q, K.mul(K.col(R, 2), z - prev)); prev = z; R = K.mm(R, M[`S${i}`]); r.Rsp.push(R); r.Jsp.push(q); });
  const C = (v) => K.add(q, K.mv(R, K.sub(v, [0, 0, SPINE[2]])));
  r.Rch = R; r.neck = C([0, 0, K.NECK]); r.Rhead = M.Rhead;
  r.headj = K.add(r.neck, K.mul(K.unit(K.add(K.col(R, 2), K.col(M.Rhead, 2))), K.HEADJ - K.NECK));
  r.head = K.add(r.headj, K.mul(K.col(M.Rhead, 2), 0.742 - K.HEADJ));
  r.Rs = M.Rs; r.cross = V.cross; r.tip = K.add(V.cross, K.mul(K.col(M.Rs, 2), blade)); r.pommel = K.sub(V.cross, K.mul(K.col(M.Rs, 2), pommel)); r.lf = V.lf.slice(0, 2);
  if (messer) { r.hR = 'handshake'; r.hL = 'free'; }
  ['R', 'L'].forEach((s, i) => {
    const g = i ? 1 : -1, mirror = (v) => [g * v[0], v[1], v[2]], Rc = K.mm(R, M[`cl${s}`]), c0 = C(mirror(K.CLAV)), S = K.add(c0, K.mv(Rc, mirror(K.sub(K.SHO, K.CLAV))));
    const freeL = messer && s === 'L';
    const W = freeL ? K.add(r.neck, K.mv(R, V.offL)) : K.add(V.cross, K.mv(M.Rs, V[`off${s}`]));
    r[`Rcl${s}`] = Rc; r[`cl${s}`] = c0; r[`sh${s}`] = S; r[`wr${s}`] = W; r[`Rh${s}`] = K.mm(freeL ? R : M.Rs, M[`G${s}`]); r[`ha${s}`] = K.add(W, K.mul(K.col(r[`Rh${s}`], 1), freeL ? 0.08 : 0.085));
    [r[`el${s}`], r[`en${s}`]] = bend(S, W, UARM, FARM, K.mv(R, V[`en${s}`]));
    const ft = K.unit([V[`ft${s}`][0], V[`ft${s}`][1], 0]), [Rf, Rt] = K.footLift(ft, r.lf[i]), hip = K.add(V.pel, K.mul(K.col(M.Rpel, 0), g * HIP));
    let A = V[`an${s}`];
    const reach = K.sub(A, hip), d = K.len(reach);
    if (d > (THIGH + SHIN) * 0.9995) A = K.add(hip, K.mul(reach, (THIGH + SHIN) * 0.9995 / d));
    r[`ft${s}`] = ft; r[`an${s}`] = A; r[`Rf${s}`] = Rf; r[`Rt${s}`] = Rt; r[`hi${s}`] = hip; r[`ball${s}`] = K.add(A, K.mv(Rf, [0, K.TOE_Y, K.TOE_Z]));
    r[`to${s}`] = K.add(K.add(r[`ball${s}`], K.mul(ft, 0.15 - K.TOE_Y)), [0, 0, -(0.05 + K.TOE_Z)]);
    [r[`kn${s}`], r[`kp${s}`]] = bend(hip, A, THIGH, SHIN, V[`kp${s}`]);
  });
  return r;
}

const FLOW = 0.3, STOP = 0.5, LEAD = 0.6;

function chain(flow, start, ids, through = true) {
  const clips = [];
  let t = LEAD, x = 0, y = 0;
  ids.forEach((id, i) => {
    const m = flow.moves[id];
    m.f ??= decode(m);
    if (i) t += through ? -(flow.tight?.[`${ids[i - 1]}>${id}`] ?? FLOW) : STOP;
    clips.push({ id, m, start: t, end: t + m.length, x, y });
    t += m.length; x += m.shift[0]; y += m.shift[1];
  });
  const rest = flow.guards[start].f ??= decode(flow.guards[start]);
  return { clips, length: t, rest, end: [x, y] };
}

function numbers(c, t, fps) {
  if (!c.clips.length) return c.rest;
  const world = (k, time) => moved(sample(k.m.f, time, k.m.fps ?? fps), k.x, k.y);
  let i = c.clips.findLastIndex((k) => t >= k.start);
  if (i < 0) return world(c.clips[0], 0);
  const now = c.clips[i], before = c.clips[i - 1];
  if (!before || t >= before.end) return world(now, t - now.start);
  return join(world(before, t - before.start), world(now, 0), world(now, t - now.start));
}

module.exports = { K, decode, sample, moved, join, skeleton, chain, numbers, SIZE, FLOW };
