import P from '../../bake/in/pose.mjs';
import fs from 'fs';
const d = JSON.parse(fs.readFileSync(new URL('../../bake/in/duel.json', import.meta.url))),
  FPS = 60;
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
    n = Math.max(2, Math.round(m.length * FPS) + 1);
  return {
    name,
    from: m.a,
    to: m.b,
    length: m.length,
    frames: Array.from({ length: n }, (_, k) =>
      flat(P.sample(f, Math.min(m.length, k / FPS), d.fps))
    ),
  };
});
const dir = new URL('./clips/', import.meta.url);
fs.mkdirSync(dir, { recursive: true });
fs.writeFileSync(new URL('./clips.json', dir), JSON.stringify({ fps: FPS, clips }));
console.log(clips.map((c) => `${c.name} ${c.frames.length}`).join(', '));
