import P from '../bake/in/pose.mjs';
import fs from 'fs';
const d = JSON.parse(fs.readFileSync(new URL('../bake/in/moves.json', import.meta.url))),
  { segd } = P.K,
  G = Object.keys(d.guards);
const parts = (r) => ({
  thighR: [r.hiR, r.knR, 0.07],
  thighL: [r.hiL, r.knL, 0.07],
  shinR: [r.knR, r.anR, 0.05],
  shinL: [r.knL, r.anL, 0.05],
  trunk: [r.pel, r.neck, 0.1],
  head: [r.headj, r.head, 0.085],
});
const near = (n) => {
  const r = P.skeleton(n);
  return Object.entries(parts(r))
    .map(([k, [a, b, w]]) => [segd(r.cross, r.tip, a, b) - w, k])
    .sort((x, y) => x[0] - y[0])[0];
};
const left = (g) => d.guards[g].side.startsWith('left');
const out = [];
for (const a of G)
  for (const b of G) {
    const [x, y] = [a, b].map((g) => g.replace('_other', ''));
    if (a === b || x === 'Nebenhut2' || y === 'Nebenhut2' || (x !== y && left(a) !== left(b)))
      continue;
    const id = [`${a}-${b}`, `${a}-${b}-back`].find((k) => d.moves[k]);
    let at, len;
    if (id) {
      const m = d.moves[id],
        f = P.decode(m);
      len = m.length;
      at = (t) => P.sample(f, t, 30);
    } else {
      const c = P.chain(d, a, d.routes[`${a}-${b}`]),
        t0 = c.clips[0].start;
      len = c.length - t0;
      at = (t) => P.numbers(c, t0 + t, 30);
    }
    let w = [9];
    for (let t = 0; t <= len; t += 1 / 60) {
      const x = near(at(t));
      if (x[0] < w[0]) w = [...x, t / len];
    }
    out.push([w[0], `${a}-${b}`, w[1], w[2]]);
  }
out.sort((x, y) => x[0] - y[0]);
console.log(
  `blade inside the body in ${out.filter((o) => o[0] < 0).length} of ${out.length} moves; closest:`
);
for (const o of out.slice(0, 10))
  console.log(`${(o[0] * 1000).toFixed(0)} mm  ${o[1]}  ${o[2]}  at ${(o[3] * 100).toFixed(0)}%`);
