const fs = require('fs'), P = require('./pose.js'), { leave } = require('./live.js');
const [file, step] = process.argv.slice(2), flow = JSON.parse(fs.readFileSync(file)), jobs = JSON.parse(fs.readFileSync(0)), W = flow.weapon || 'feder';
const KEEP = ['Rpel', 'pel', 'neck', 'Rch', 'Rhead', 'headj', 'head', 'Rs', 'cross', 'tip', 'pommel', 'lf', 'Rsp', 'Jsp', ...['R', 'L'].flatMap((s) => ['Rcl', 'cl', 'sh', 'Rh', 'wr', 'ha', 'el', 'en', 'hi', 'an', 'ft', 'to', 'kn', 'kp'].map((k) => k + s))];
const round = (v) => (Array.isArray(v) ? v.map(round) : typeof v === 'number' ? Math.round(v * 1e5) / 1e5 : v);
const packPose = (r) => { const o = Object.fromEntries(KEEP.map((k) => [k, round(r[k])])); if (W === 'messer') { o.hR = 'handshake'; o.hL = 'free'; } return o; };
for (const j of jobs) {
  if (j.at !== undefined) {
    const [a, b] = j.ids.map((id) => P.decode(flow.moves[id])), dt = 1 / 120, was = (t) => P.sample(a, t, flow.fps), next = leave(was(j.at), was(j.at - dt), dt, b, flow.fps, j.within), men = [];
    for (let t = -0.2; t <= 0.6; t += 1 / +step) { const r = P.skeleton(t < 0 ? was(Math.max(0, j.at + t)) : next(t), W); men.push(packPose(r)); }
    console.log(JSON.stringify({ name: j.ids.join('>'), men: [men], from: j.at }));
    continue;
  }
  const c = P.chain({ ...flow, tight: j.tight ?? flow.tight }, flow.moves[j.ids[0]].from, j.ids), a = j.join ? c.clips[1].start - 0.35 : 0, b = j.join ? c.clips[0].end + 0.35 : c.length + 0.1, men = [];
  for (let t = a; t <= b; t += 1 / +step) { const r = P.skeleton(P.numbers(c, t, flow.fps), W); men.push(packPose(r)); }
  let near = [0, 0];
  if (j.join) {
    const rest = P.skeleton(P.sample(P.decode(flow.guards[c.clips[1].m.from]), 0, flow.fps), W), hilt = (r) => P.K.sub(r.cross, r.pel), off = men.map((r) => [(Math.acos(Math.min(1, P.K.dot(P.K.col(r.Rs, 2), P.K.col(rest.Rs, 2)))) * 180) / Math.PI, P.K.len(P.K.sub(hilt(r), hilt(rest))) * 100]);
    near = off.reduce((x, y) => (y[0] / 2 + y[1] < x[0] / 2 + x[1] ? y : x)).map(Math.round);
  }
  console.log(JSON.stringify({ name: j.ids.join('>'), men: [men], from: a, start: c.clips[0].start, near }));
}
