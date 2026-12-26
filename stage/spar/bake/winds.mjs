import fs from 'fs';
import P from '../../bake/in/pose.mjs';
import { told } from '../../bake/stands.mjs';

const d = JSON.parse(fs.readFileSync(new URL('../../bake/in/winds.json', import.meta.url)));
const round = (x) => Math.round(x * 1e6) / 1e6;
const flat = (n) =>
  Object.fromEntries(
    Object.entries(P.K.frames(P.skeleton(n))).map(([b, v]) => [
      b,
      [...v.R.flat(), ...v.p].map(round),
    ])
  );
const clips = Object.entries(d.moves).map(([name, m]) => {
  const f = P.decode(m),
    n = f.length / P.SIZE,
    frames = Array.from({ length: n }, (_, k) => P.sample(f, k / d.fps, d.fps));
  return {
    file: name,
    from: m.grip,
    to: m.to,
    via: null,
    length: m.length,
    shift: m.shift,
    ...told({ hit: m.hit, kind: 'thrust', step: 'advance' }, frames.map(P.skeleton), d.fps),
    frames: frames.map(flat),
  };
});
fs.mkdirSync(new URL('../../bake/clips/', import.meta.url), { recursive: true });
fs.writeFileSync(
  new URL('../../bake/clips/winds.json', import.meta.url),
  JSON.stringify({ clips })
);
console.log(
  clips.map((c) => `${c.file} ${c.frames.length} ${c.stands.map((s) => s.slice(0, 3))}`).join('\n')
);
