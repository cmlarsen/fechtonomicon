import P from './in/pose.mjs';
import fs from 'fs';
const d = JSON.parse(fs.readFileSync(new URL('./in/moves.json', import.meta.url)));
const order = [
  'Zornhut',
  'Tag',
  'Ochs',
  'Langort',
  'Pflug',
  'Alber',
  'Einhorn',
  'Schluessel',
  'Hangetort',
  'Eisenport',
  'Schrankhut',
  'Nebenhut',
  'Wechsel',
];
const places = [...order, ...order.map((g) => `${g}_other`)],
  left = (g) => d.guards[g].side.startsWith('left');
const linked = (a, b) =>
  a !== b && (left(a) === left(b) || a.replace('_other', '') === b.replace('_other', ''));
const round = (x) => Math.round(x * 1e6) / 1e6;
const flat = (n) => {
  const B = P.K.frames(P.skeleton(n));
  return Object.fromEntries(
    Object.entries(B).map(([b, v]) => [b, [...v.R.flat(), ...v.p].map(round)])
  );
};
const acts = JSON.parse(fs.readFileSync(new URL('./in/acts.json', import.meta.url)));
const STEPS = {
  pass: ['Pflug_other-Pflug', 'Pflug-Pflug_other'],
  pass_back: ['Pflug_other-Pflug-back', 'Pflug-Pflug_other-back'],
  gather: ['gather'],
  gather_back: ['gather_back'],
  advance: ['advance'],
  retreat: ['retreat'],
  slope: ['slope', 'slope_other'],
  triangle: ['triangle', 'triangle<'],
  triangle2: ['triangle2'],
  broken: ['broken'],
};
const rest = {};
let worst = 0,
  at_ = '';
const kinds = { direct: 0, back: 0, routed: [], missing: [] };
const gap = (a, b) => {
  let m = 0;
  for (let i = P.SIZE - 39; i < P.SIZE; i++) m = Math.max(m, Math.abs(a[i] - b[i]));
  return m;
};
const turned = (v, a) => [
  v[0] * Math.cos(a) - v[1] * Math.sin(a),
  v[0] * Math.sin(a) + v[1] * Math.cos(a),
];
const stands = (R, fps = d.fps) => {
  const out = [];
  for (const s of ['R', 'L']) {
    let from = 0;
    const still = R.map((r, i) => {
      const o = R[Math.max(i - 1, 0)],
        n = R[Math.min(i + 1, R.length - 1)];
      return (
        (Math.hypot(n[`ball${s}`][0] - o[`ball${s}`][0], n[`ball${s}`][1] - o[`ball${s}`][1]) *
          fps) /
          2 <
          0.12 && r[`an${s}`][2] < R[0][`an${s}`][2] + 0.05
      );
    });
    for (let i = 0; i <= R.length; i++) {
      if (still[i]) continue;
      if (i - from > 2) {
        const a = R[from],
          b = R[i - 1],
          mid = R[(from + i - 1) >> 1];
        out.push(
          [
            s,
            from / fps,
            i === R.length ? 1e3 : (i - 1) / fps,
            ...mid[`ball${s}`].slice(0, 2),
            ...[a, b].map((r) => Math.atan2(r[`ft${s}`][1], r[`ft${s}`][0])),
          ].map((x) => (typeof x === 'number' ? round(x) : x))
        );
      }
      from = i + 1;
    }
  }
  return out;
};
const told = (m, R) => ({
  turn: 0,
  hit: m.hit && ['cut', 'rise', 'thrust'].includes(m.kind) ? m.hit : -1,
  step: m.step ?? 'pass',
  stands: stands(R, m.fps),
});
const dir = new URL('./clips/', import.meta.url);
fs.rmSync(dir, { recursive: true, force: true });
fs.mkdirSync(dir);
for (const a of places) {
  const clips = [];
  for (const b of places) {
    if (!linked(a, b)) continue;
    const id = [`${a}-${b}`, `${a}-${b}-back`].find((k) => d.moves[k]);
    let n,
      at,
      shift,
      length,
      via = null;
    if (id) {
      const m = d.moves[id],
        f = P.decode(m);
      kinds[id.endsWith('-back') ? 'back' : 'direct']++;
      n = f.length / P.SIZE;
      length = m.length;
      shift = m.shift;
      at = (k) => P.sample(f, k / d.fps, d.fps);
    } else if (!d.routes[`${a}-${b}`]) {
      kinds.missing.push(`${a}-${b}`);
      continue;
    } else {
      const ids = d.routes[`${a}-${b}`],
        c = P.chain(d, a, ids),
        t0 = c.clips[0].start;
      via = ids[0].split('-')[1];
      kinds.routed.push(`${a} to ${b} by ${via}`);
      length = c.length - t0;
      n = Math.round(length * d.fps) + 1;
      shift = c.end;
      at = (k) => P.numbers(c, t0 + (length * k) / (n - 1), d.fps);
    }
    const start = at(0),
      end = P.moved(at(n - 1), -shift[0], -shift[1]);
    for (const [g, p] of [
      [a, start],
      [b, end],
    ]) {
      rest[g] ??= p;
      if (gap(rest[g], p) > worst) {
        worst = gap(rest[g], p);
        at_ = `${a}-${b}`;
      }
    }
    const poses = Array.from({ length: n }, (_, k) => at(k));
    clips.push({
      file: `${a}-${b}`,
      from: a,
      to: b,
      via,
      length,
      shift,
      ...told(id ? d.moves[id] : {}, poses.map(P.skeleton)),
      frames: poses.map(flat),
    });
  }
  fs.writeFileSync(
    new URL(`./${a}.json`, dir),
    JSON.stringify({
      order,
      sides: Object.fromEntries(
        order.map((g) => [
          g,
          [d.guards[g], d.guards[`${g}_other`]].map((x) => ({ side: x.side, source: x.source })),
        ])
      ),
      clips,
    })
  );
}
const named = (id) =>
  id.endsWith('-back') && !d.moves[id.slice(0, -5)] && linked(...id.slice(0, -5).split('-'))
    ? id.slice(0, -5)
    : id;
const wanted = [
    ...new Set([
      ...Object.values(acts.plan).flatMap((x) => Object.values(x).flat()),
      ...Object.values(STEPS).flat(),
    ]),
  ].filter((id) => !(id.split('-').length === 2 && linked(...id.split('-'))) && named(id) === id),
  extra = [];
for (const id of wanted) {
  const home = id.endsWith('<'),
    m = d.moves[home ? id.slice(0, -1) : id],
    f = P.decode(m),
    n = f.length / P.SIZE,
    go = (k) => P.sample(f, (home ? n - 1 - k : k) / d.fps, d.fps);
  const frames = Array.from({ length: n }, (_, k) => go(k)),
    R = frames.map(P.skeleton),
    turn = ((m.moves && !home ? (m.turn ?? 0) : 0) * Math.PI) / 180,
    first = home ? R[n - 1] : R[0],
    last = home ? R[0] : R[n - 1];
  const spun = turned(first.pel, turn),
    shift =
      home || id === 'triangle'
        ? [0, 0]
        : turn
          ? [last.pel[0] - spun[0], last.pel[1] - spun[1]]
          : m.shift;
  extra.push({
    file: id.replace('<', '-home'),
    from: m.from,
    to: m.to,
    via: null,
    length: m.length,
    shift,
    ...told(m, R),
    turn,
    frames: frames.map(flat),
  });
}
for (let k = 0; k < 6; k++)
  fs.writeFileSync(
    new URL(`./acts${k}.json`, dir),
    JSON.stringify({ clips: extra.filter((_, i) => i % 6 === k) })
  );
fs.writeFileSync(
  new URL('./plan.json', dir),
  JSON.stringify({
    acts: Object.fromEntries(
      Object.entries(acts.plan).map(([a, x]) => [
        a,
        Object.fromEntries(Object.entries(x).map(([g, i]) => [g, i.map(named)])),
      ])
    ),
    tight: Object.fromEntries(
      Object.entries(acts.tight).map(([k, v]) => [k.split('>').map(named).join('>'), v])
    ),
    steps: Object.fromEntries(
      Object.entries(STEPS).map(([k, v]) => [k, v.map((i) => named(i).replace('<', '-home'))])
    ),
  })
);
console.log(extra.length, 'strokes, thrusts and steps');
console.log(
  kinds.direct,
  'direct,',
  kinds.back,
  'back, routed',
  kinds.routed,
  'missing',
  kinds.missing.length,
  kinds.missing.slice(0, 6),
  'worst mismatch where moves meet, metres:',
  worst.toFixed(5),
  at_
);
if (kinds.missing.length) process.exitCode = 1;
