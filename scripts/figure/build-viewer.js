#!/usr/bin/env node
// Bundles the 3D viewer and three.js into one HTML page for the WebView on iOS and Android.
// Run it after changing src/figure/viewer.ts, rig.ts or webviewEntry.ts.

const fs = require('node:fs');
const path = require('node:path');
const esbuild = require('esbuild');

const root = path.join(__dirname, '..', '..');
const { outputFiles } = esbuild.buildSync({
  entryPoints: [path.join(root, 'src/figure/webviewEntry.ts')],
  bundle: true,
  minify: true,
  write: false,
  format: 'iife',
  target: ['safari15', 'chrome90'],
  legalComments: 'none',
});
const script = outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no"><style>html,body{margin:0;height:100%;overflow:hidden;background:transparent}canvas{display:block;width:100%;height:100%}</style></head><body><canvas></canvas><script>${script}</script></body></html>`;
const out = path.join(root, 'assets/figure/viewer.json');
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, JSON.stringify({ html }));
console.log(`viewer.json ${Math.round(fs.statSync(out).size / 1024)} KB`);
