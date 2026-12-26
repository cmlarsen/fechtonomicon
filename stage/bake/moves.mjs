import P from './in/pose.mjs'; import fs from 'fs';
const d = JSON.parse(fs.readFileSync(new URL('./in/moves.json', import.meta.url)));
const order = ['Zornhut','Tag','Ochs','Langort','Pflug','Alber','Einhorn','Schluessel','Hangetort','Eisenport','Schrankhut','Nebenhut','Wechsel'];
const places = [...order, ...order.map((g) => `${g}_other`)], left = (g) => d.guards[g].side.startsWith('left');
const linked = (a, b) => a !== b && (left(a) === left(b) || a.replace('_other', '') === b.replace('_other', ''));
const round = (x) => Math.round(x * 1e6) / 1e6;
const flat = (n) => { const B = P.K.frames(P.skeleton(n)); return Object.fromEntries(Object.entries(B).map(([b, v]) => [b, [...v.R.flat(), ...v.p].map(round)])); };
const rest = {}; let worst = 0; const kinds = { direct: 0, back: 0, routed: [], missing: [] };
const gap = (a, b) => { let m = 0; for (let i = P.SIZE - 39; i < P.SIZE; i++) m = Math.max(m, Math.abs(a[i] - b[i])); return m; };
const dir = new URL('./clips/', import.meta.url); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir);
for (const a of places) {
  const clips = [];
  for (const b of places) {
    if (!linked(a, b)) continue;
    const id = [`${a}-${b}`, `${a}-${b}-back`].find((k) => d.moves[k]);
    let n, at, shift, length, via = null;
    if (id) {
      const m = d.moves[id], f = P.decode(m);
      kinds[id.endsWith('-back') ? 'back' : 'direct']++;
      n = f.length / P.SIZE; length = m.length; shift = m.shift; at = (k) => P.sample(f, k / d.fps, d.fps);
    } else if (!d.routes[`${a}-${b}`]) {
      kinds.missing.push(`${a}-${b}`);
      continue;
    } else {
      const ids = d.routes[`${a}-${b}`], c = P.chain(d, a, ids), t0 = c.clips[0].start;
      via = ids[0].split('-')[1]; kinds.routed.push(`${a} to ${b} by ${via}`);
      length = c.length - t0; n = Math.round(length * d.fps) + 1; shift = c.end; at = (k) => P.numbers(c, t0 + length * k / (n - 1), d.fps);
    }
    const start = at(0), end = P.moved(at(n - 1), -shift[0], -shift[1]);
    for (const [g, p] of [[a, start], [b, end]]) { rest[g] ??= p; worst = Math.max(worst, gap(rest[g], p)); }
    clips.push({ from: a, to: b, via, length, shift, frames: Array.from({ length: n }, (_, k) => flat(at(k))) });
  }
  fs.writeFileSync(new URL(`./${a}.json`, dir), JSON.stringify({ order, sides: Object.fromEntries(order.map((g) => [g, [d.guards[g], d.guards[`${g}_other`]].map((x) => ({ side: x.side, source: x.source }))])), clips }));
}
console.log(kinds.direct, 'direct,', kinds.back, 'back, routed', kinds.routed, 'missing', kinds.missing.length, kinds.missing.slice(0, 6), 'worst mismatch where moves meet, metres:', worst.toFixed(5));
if (kinds.missing.length) process.exitCode = 1;
