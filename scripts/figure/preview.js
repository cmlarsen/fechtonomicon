#!/usr/bin/env node
// Builds a page that shows the app's cards (assets/figure) in the app's own viewer, to look at after build_data.py.
// Usage: node scripts/figure/preview.js OUT_FOLDER, then open OUT_FOLDER/index.html (twelve cards a page, a browser
// allows no more 3D views at once; ?page=2, &turn=1.6 turns every figure by that many radians).

const fs = require('node:fs');
const path = require('node:path');
const esbuild = require('esbuild');

const root = path.join(__dirname, '..', '..');
const figure = path.join(root, 'assets', 'figure');
const out = process.argv[2];
if (!out) {
  console.error('Usage: node scripts/figure/preview.js OUT_FOLDER');
  process.exit(1);
}
const poses = fs
  .readdirSync(path.join(figure, 'poses'))
  .filter((f) => f.endsWith('.json'))
  .sort();
const entry = `
import { createFigureViewer } from ${JSON.stringify(path.join(root, 'src/figure/viewer'))};
import rig from ${JSON.stringify(path.join(figure, 'rig.json'))};
${poses.map((f, i) => `import p${i} from ${JSON.stringify(path.join(figure, 'poses', f))};`).join('\n')}
const all = [${poses.map((f, i) => `[${JSON.stringify(f.slice(0, -5))}, p${i}]`).join(',')}];
const q = new URLSearchParams(location.search);
const page = Number(q.get('page') || 1);
const turn = Number(q.get('turn') || 0);
const nav = document.createElement('nav');
for (let i = 1; i <= Math.ceil(all.length / 12); i++) {
  const a = document.createElement('a');
  a.href = '?page=' + i + '&turn=' + turn;
  a.textContent = (i === page ? '[' + i + ']' : i) + ' ';
  nav.append(a);
}
document.body.append(nav);
for (const [name, pose] of all.slice((page - 1) * 12, page * 12)) {
  const card = document.createElement('div');
  const canvas = document.createElement('canvas');
  card.append(name, canvas);
  document.body.append(card);
  const viewer = createFigureViewer({ canvas, rig, onMoved: () => {} });
  viewer.show({ pose });
  if (turn) viewer.turn(turn, 0);
}
`;
const { outputFiles } = esbuild.buildSync({
  stdin: { contents: entry, resolveDir: root, loader: 'ts' },
  bundle: true,
  minify: true,
  write: false,
  format: 'iife',
});
fs.mkdirSync(out, { recursive: true });
fs.writeFileSync(path.join(out, 'cards.js'), outputFiles[0].text);
fs.writeFileSync(
  path.join(out, 'index.html'),
  '<!DOCTYPE html><meta charset="utf-8"><title>Cards</title><style>body{margin:0;display:flex;flex-wrap:wrap;font:14px sans-serif;background:#efe7d8}nav{width:100%}div{width:310px}canvas{width:310px;height:300px;display:block}</style><body><script src="cards.js"></script>'
);
console.log(`${poses.length} cards, ${path.join(out, 'index.html')}`);
