import P from './in/pose.mjs';
import fs from 'fs';
import { createRequire } from 'module';
import { told } from './stands.mjs';
const require = createRequire(import.meta.url);
const PMesser = require('../../oscar/meyer/motion/guards/pose.js');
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
const danzig = JSON.parse(fs.readFileSync(new URL('./in/danzig.json', import.meta.url)));
const danzigOrder = [
  'TagShoulder',
  'TagRDL',
  'OchsRDL',
  'LangortRDL',
  'PflugRDL',
  'AlberRDL',
  'SchrankhutRDL',
];
const messerPath = new URL('./in/messer.json', import.meta.url);
const messer = fs.existsSync(messerPath) ? JSON.parse(fs.readFileSync(messerPath)) : null;
const messerOrder = [
  'Luginsland',
  'Wacht',
  'StierR',
  'StierL',
  'EberR',
  'EberL',
  'Bastei',
  'BasteiL',
  'SchrankhutR',
  'SchrankhutL',
  'LangerOrt',
  'Sprechfenster',
  'HangenderOrt',
  'GewappneteHand',
];
const fiorePath = new URL('./in/fiore.json', import.meta.url);
const fiore = fs.existsSync(fiorePath) ? JSON.parse(fs.readFileSync(fiorePath)) : null;
const fioreOrder = [
  'F_DonnaDestra',
  'F_DonnaSinistra',
  'F_Finestra',
  'F_Longa',
  'F_Breve',
  'F_PortaDiFerro',
  'F_PortaMezana',
  'F_Dente',
  'F_DenteMezano',
  'F_CodaLonga',
  'F_Bicorno',
  'F_Frontale',
];
const left = (g) => d.guards[g].side.startsWith('left');
const linked = (a, b) =>
  a !== b && (left(a) === left(b) || a.replace('_other', '') === b.replace('_other', ''));
const round = (x) => Math.round(x * 1e6) / 1e6;
const flat = (n, poseMod = P, weapon = 'feder') => {
  const B = poseMod.K.frames(poseMod.skeleton(n, weapon));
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
const MESSER_STEPS = {
  messer_pass: ['messer_pass', 'messer_pass_other'],
  messer_follow: ['messer_follow'],
  messer_back: ['messer_back', 'messer_back_other'],
  messer_spring: ['messer_spring', 'messer_spring_other'],
  messer_round: ['messer_round'],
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
const dir = new URL('./clips/', import.meta.url);
fs.rmSync(dir, { recursive: true, force: true });
fs.mkdirSync(dir);
const lay = (d, order, joined, poseMod = P, weapon = 'feder') => {
  const places = [...order, ...order.map((g) => `${g}_other`)].filter((g) => d.guards[g]);
  for (const a of places) {
    const clips = [];
    for (const b of places) {
      if (!joined(a, b)) continue;
      const id = [`${a}-${b}`, `${a}-${b}-back`].find((k) => d.moves[k]);
      let n,
        at,
        shift,
        length,
        via = null;
      if (id) {
        const m = d.moves[id],
          f = poseMod.decode(m);
        kinds[id.endsWith('-back') ? 'back' : 'direct']++;
        n = f.length / poseMod.SIZE;
        length = m.length;
        shift = m.shift;
        at = (k) => poseMod.sample(f, k / d.fps, d.fps);
      } else if (!d.routes[`${a}-${b}`]) {
        kinds.missing.push(`${a}-${b}`);
        continue;
      } else {
        const ids = d.routes[`${a}-${b}`],
          c = poseMod.chain(d, a, ids),
          t0 = c.clips[0].start;
        via = ids[0].split('-')[1];
        kinds.routed.push(`${a} to ${b} by ${via}`);
        length = c.length - t0;
        n = Math.round(length * d.fps) + 1;
        shift = c.end;
        at = (k) => poseMod.numbers(c, t0 + (length * k) / (n - 1), d.fps);
      }
      const start = at(0),
        end = poseMod.moved(at(n - 1), -shift[0], -shift[1]);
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
        ...told(
          id ? d.moves[id] : {},
          poses.map((x) => poseMod.skeleton(x, weapon)),
          d.fps
        ),
        frames: poses.map((x) => flat(x, poseMod, weapon)),
      });
    }
    fs.writeFileSync(
      new URL(`./${a}.json`, dir),
      JSON.stringify({
        order,
        sides: Object.fromEntries(
          order.map((g) => [
            g,
            [d.guards[g], d.guards[`${g}_other`] ?? d.guards[g]].map((x) => ({
              side: x.side,
              source: x.source,
            })),
          ])
        ),
        clips,
      })
    );
  }
};
lay(d, order, linked);
lay(danzig, danzigOrder, (a, b) => a !== b);
if (messer) lay(messer, messerOrder, (a, b) => a !== b, PMesser, 'messer');
if (fiore) lay(fiore, fioreOrder, (a, b) => a !== b);
const known = (d, joined) => (id) =>
  id.endsWith('-back') && !d.moves[id.slice(0, -5)] && joined(...id.slice(0, -5).split('-'))
    ? id.slice(0, -5)
    : id;
const strokes = (d, ids, joined, poseMod = P, weapon = 'feder') => {
  const named = known(d, joined),
    out = [];
  const wanted = [...new Set(ids)].filter(
    (id) => !(id.split('-').length === 2 && joined(...id.split('-'))) && named(id) === id
  );
  for (const id of wanted) {
    const home = id.endsWith('<'),
      m = d.moves[home ? id.slice(0, -1) : id],
      f = poseMod.decode(m),
      n = f.length / poseMod.SIZE,
      go = (k) => poseMod.sample(f, (home ? n - 1 - k : k) / d.fps, d.fps);
    const frames = Array.from({ length: n }, (_, k) => go(k)),
      R = frames.map((x) => poseMod.skeleton(x, weapon)),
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
    out.push({
      file: id.replace('<', '-home'),
      from: m.from,
      to: m.to,
      via: null,
      length: m.length,
      shift,
      ...told(m, R, d.fps),
      turn,
      frames: frames.map((x) => flat(x, poseMod, weapon)),
    });
  }
  return out;
};
const share = (name, clips, parts) => {
  for (let k = 0; k < parts; k++)
    fs.writeFileSync(
      new URL(`./${name}${k}.json`, dir),
      JSON.stringify({ clips: clips.filter((_, i) => i % parts === k) })
    );
};
const planned = (plan) => Object.values(plan).flatMap((x) => Object.values(x).flat());
const between = (a, b) => danzigOrder.includes(a.replace('_other', '')) && a !== b;
const betweenMesser = (a, b) => messerOrder.includes(a) && messerOrder.includes(b) && a !== b;
const named = known(d, linked);
const extra = strokes(
  d,
  [
    ...planned(acts.plan),
    ...Object.values(STEPS).flat(),
    ...Object.values(acts.quick).flatMap((x) => x.map((y) => y[1])),
  ],
  linked
);
const after = strokes(danzig, planned(danzig.plan), between);
const messerExtra = messer
  ? strokes(
      messer,
      [...planned(messer.plan), ...Object.values(MESSER_STEPS).flat()],
      betweenMesser,
      PMesser,
      'messer'
    )
  : [];
const messerNamed = messer ? known(messer, betweenMesser) : (x) => x;
share('acts', extra, 6);
share('danzig', after, 3);
if (messer) share('messer', messerExtra, 2);
fs.writeFileSync(
  new URL('./plan.json', dir),
  JSON.stringify({
    acts: Object.fromEntries(
      Object.entries(acts.plan).map(([a, x]) => [
        a,
        Object.fromEntries(Object.entries(x).map(([g, i]) => [g, i.map(named)])),
      ])
    ),
    quick: acts.quick,
    danzig_acts: danzig.plan,
    ...(messer
      ? {
          messer_acts: Object.fromEntries(
            Object.entries(messer.plan).map(([a, x]) => [
              a,
              Object.fromEntries(Object.entries(x).map(([g, i]) => [g, i.map(messerNamed)])),
            ])
          ),
        }
      : {}),
    tight: {
      ...danzig.tight,
      ...(messer ? messer.tight : {}),
      ...(fiore ? fiore.tight : {}),
      ...Object.fromEntries(
        Object.entries(acts.tight).map(([k, v]) => [k.split('>').map(named).join('>'), v])
      ),
    },
    steps: {
      ...Object.fromEntries(
        Object.entries(STEPS).map(([k, v]) => [k, v.map((i) => named(i).replace('<', '-home'))])
      ),
      ...(messer ? MESSER_STEPS : {}),
    },
  })
);
console.log(
  extra.length,
  'strokes, thrusts and steps,',
  after.length,
  'after Danzig,',
  messerExtra.length,
  'messer extras'
);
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
