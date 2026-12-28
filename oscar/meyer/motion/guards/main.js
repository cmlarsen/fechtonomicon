import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import P from './pose.js';

const $ = (q) => document.querySelector(q), F = window.FLOW, { K } = P, WEAPON = F.weapon || 'feder', STORE_KEY = WEAPON === 'messer' ? 'oscar-messer-guards' : 'oscar-guards';
const DEFAULT_SETS = [
  ['Plow to Ox', 'Pflug', ['Pflug-Ochs']],
  ['Ox to a thrust', 'Ochs', ['Ochs-Langort']],
  ['Day, Oberhau to Change, thrust to Longpoint', 'Tag', ['Tag-Wechsel', 'Wechsel-Langort']],
  ['Zornhau line, down and back up', 'Zornhut', ['Zornhut-Wechsel', 'Wechsel-Zornhut']],
  ['Low to high: Crossed guard to Unicorn', 'Schrankhut', ['Schrankhut-Hangetort', 'Hangetort-Einhorn']],
  ['Unterhau, then Oberhau', 'Nebenhut', ['Nebenhut-Langort', 'Langort-Tag', 'Tag-Alber']],
];
const SETS = (F.sets || DEFAULT_SETS).filter(([, , ids]) => ids.every((id) => F.moves[id]));

const canvas = $('canvas'), stage = $('#stage'), scrub = $('#scrub');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
const scene = new THREE.Scene();
scene.background = new THREE.Color('#e4d9c4');
scene.fog = new THREE.Fog('#e4d9c4', 9, 22);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.35;
const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 60), orbit = new OrbitControls(camera, canvas);
orbit.maxPolarAngle = 1.6;
orbit.minDistance = 1.2;
orbit.maxDistance = 12;
scene.add(new THREE.HemisphereLight('#fff6e6', '#8d7b62', 1.1));
const sun = new THREE.DirectionalLight('#ffffff', 2.4);
sun.castShadow = true;
sun.shadow.normalBias = 0.02;
sun.shadow.bias = -0.0005;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -2.6, right: 2.6, top: 2.6, bottom: -2.6 });
scene.add(sun, sun.target);
const floor = new THREE.Mesh(new THREE.CircleGeometry(40, 64), new THREE.MeshStandardMaterial({ color: '#d9ccb4', roughness: 1 }));
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);
const ticks = new THREE.BufferGeometry(), marks = [-8, 0, 0, 16, 0, 0];
for (let x = -8; x <= 16; x += 0.5) marks.push(x, 0, x % 1 ? -0.05 : -0.11, x, 0, x % 1 ? 0.05 : 0.11);
ticks.setAttribute('position', new THREE.Float32BufferAttribute(marks, 3));
const ruler = new THREE.LineSegments(ticks, new THREE.LineBasicMaterial({ color: '#9b8a6d' }));
ruler.position.y = 0.002;
scene.add(ruler);

const UP = new THREE.Matrix4().set(1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1), DOWN = UP.clone().invert();
const world = ({ R, p }) => UP.clone().multiply(new THREE.Matrix4().set(...R[0], p[0], ...R[1], p[1], ...R[2], p[2], 0, 0, 0, 1)).multiply(DOWN);
const plain = (name) => name.replace(/[^\w]/g, '');
const FINGERS = {};
Object.entries(window.MAN.fingers).forEach(([guard, bones]) => {
  FINGERS[guard] = Object.entries(bones).map(([name, m]) => {
    const M = new THREE.Matrix4().set(...m.flat(), 0, 0, 0, 1), p = new THREE.Vector3(), q = new THREE.Quaternion();
    M.decompose(p, q, new THREE.Vector3());
    return { name, p, q };
  });
});

class Man {
  constructor(root) {
    this.root = root;
    this.bones = {};
    root.traverse((o) => { if (o.isBone) this.bones[o.name] = o; });
    this.order = [];
    root.traverse((o) => { if (o.isBone) this.order.push(o); });
  }

  measure(frames, guard) {
    this.root.updateMatrixWorld(true);
    const fix = {};
    const note = (name, known) => { const b = this.bones[plain(name)]; if (b) fix[b.name] = known.clone().invert().multiply(b.matrixWorld); };
    Object.entries(frames).forEach(([name, f]) => note(name, world(f)));
    FINGERS[guard].forEach(({ name, p, q }) => note(name, this.finger(frames, name, p, q)));
    return fix;
  }

  finger(frames, name, p, q) {
    const f = frames[`hand.${name.slice(-1)}`];
    return UP.clone().multiply(new THREE.Matrix4().set(...f.R[0], f.p[0], ...f.R[1], f.p[1], ...f.R[2], f.p[2], 0, 0, 0, 1)).multiply(new THREE.Matrix4().compose(p, q, new THREE.Vector3(1, 1, 1))).multiply(DOWN);
  }

  pose(r, fix, a, b, s) {
    const frames = K.frames(r), want = {};
    Object.entries(frames).forEach(([name, f]) => { const n = plain(name); if (fix[n]) want[n] = world(f).multiply(fix[n]); });
    if (FINGERS[a] && FINGERS[b]) FINGERS[a].forEach((x, i) => {
      const y = FINGERS[b][i], n = plain(x.name);
      if (fix[n]) want[n] = this.finger(frames, x.name, x.p.clone().lerp(y.p, s), x.q.clone().slerp(y.q, s)).multiply(fix[n]);
    });
    this.order.forEach((o) => {
      if (want[o.name]) {
        o.matrix.copy(o.parent.matrixWorld).invert().multiply(want[o.name]);
        o.matrix.decompose(o.position, o.quaternion, o.scale);
      }
      o.updateMatrix();
      o.matrixWorld.multiplyMatrices(o.parent.matrixWorld, o.matrix);
    });
    return frames;
  }
}

const TRAIL = 46, SPAN = 0.42;
const ribbon = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, side: THREE.DoubleSide, depthWrite: false, toneMapped: false }));
ribbon.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(TRAIL * 6), 3));
ribbon.geometry.setAttribute('color', new THREE.BufferAttribute(new Float32Array(TRAIL * 8), 4));
ribbon.geometry.setIndex(Array.from({ length: TRAIL - 1 }, (_, i) => [2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2]).flat());
ribbon.frustumCulled = false;
scene.add(ribbon);
const LONG = new THREE.Color('#c8321c'), SHORT = new THREE.Color('#1d4e7a'), FLAT = new THREE.Color('#8f8574');

function sword(time) {
  const p = P.numbers(line, time, F.fps), at = (i) => [...p.slice(i, i + 4)], R = K.fromQuat(at(20)), c = [...p.slice(43, 46)];
  const b0 = WEAPON === 'messer' ? 0.25 : 0.45, b1 = WEAPON === 'messer' ? 0.75 : K.BLADE;
  return { a: K.add(c, K.mul(K.col(R, 2), b0)), b: K.add(c, K.mul(K.col(R, 2), b1)), edge: K.col(R, 0) };
}

function drawTrail(time) {
  ribbon.visible = $('#trail').ariaPressed === 'true';
  if (!ribbon.visible) return;
  const position = ribbon.geometry.attributes.position, colour = ribbon.geometry.attributes.color, S = Array.from({ length: TRAIL }, (_, i) => sword(Math.max(0, time - (SPAN * i) / (TRAIL - 1))));
  S.forEach((s, i) => {
    const o = S[Math.min(i + 1, TRAIL - 1)], v = K.sub(i < TRAIL - 1 ? s.b : S[i - 1].b, i < TRAIL - 1 ? o.b : s.b), speed = (K.len(v) * (TRAIL - 1)) / SPAN, lead = speed > 0.01 ? K.dot(K.unit(v), s.edge) : 0, tone = Math.abs(lead) < 0.6 ? FLAT : lead > 0 ? LONG : SHORT, fade = Math.min(1, speed / 5) * (1 - i / (TRAIL - 1)) * 0.75;
    position.setXYZ(2 * i, s.a[0], s.a[2], -s.a[1]);
    position.setXYZ(2 * i + 1, s.b[0], s.b[2], -s.b[1]);
    colour.setXYZW(2 * i, tone.r, tone.g, tone.b, 0);
    colour.setXYZW(2 * i + 1, tone.r, tone.g, tone.b, fade);
  });
  position.needsUpdate = colour.needsUpdate = true;
}

let start = 'Tag', ids = [], line, man, fix, time = 0, playing = !matchMedia('(prefers-reduced-motion: reduce)').matches, ghosts = [], focus = new THREE.Vector3(0, 0.85, 0);
const guardName = (g) => F.guards[g].name, last = () => (ids.length ? F.moves[ids.at(-1)].to : start);
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
const FOOT = { R: 'right', L: 'left' };

function steps(m) {
  if (m.step === 'offline') return `The ${FOOT[m.go]} foot leaps offline${m.hit ? ' and lands with the stroke' : ''}.`;
  if (m.step === 'pass') return `The ${FOOT[m.go]} foot passes forward${m.hit ? ' and lands with the stroke' : ''}.`;
  if (m.step === 'back') return `The ${FOOT[m.go]} foot steps back.`;
  if (m.step === 'gather') return `The ${FOOT[m.go]} foot steps in with the stroke and the ${FOOT[m.stay]} foot follows.`;
  return 'The feet stay where they are and only turn.';
}

function meaning(m) {
  const way = m.through ? ` The sword passes ${guardName(m.through)} on the way.` : '', edge = { 1: ' The long edge leads.', '-1': ' The short edge leads.', 0: '' }[m.edge];
  return `${steps(m)}${way}${edge}`;
}

function build(keep) {
  line = P.chain(F, start, ids, $('#flow').ariaPressed === 'true');
  if (!keep) time = 0;
  time = Math.min(time, line.length);
  const nav = $('#chain');
  nav.replaceChildren();
  [start, ...ids.map((id) => F.moves[id].to)].forEach((g, i) => {
    if (i) nav.append(el('span', F.moves[ids[i - 1]].name, F.moves[ids[i - 1]].kind));
    const b = el('button', guardName(g));
    b.title = `Go to ${F.guards[g].english}`;
    b.onclick = () => { pause(); time = i ? line.clips[i - 1].end - (line.clips[i] && $('#flow').ariaPressed === 'true' ? P.FLOW / 2 : 0) : 0; };
    nav.append(b);
  });
  const edit = el('div'), undo = el('button', 'Undo'), clear = el('button', 'New');
  edit.id = 'edit';
  undo.disabled = !ids.length;
  undo.onclick = () => { ids.pop(); build(); };
  clear.onclick = () => { ids = []; start = ''; pick(); };
  edit.append(undo, clear);
  nav.append(edit);
  $('#marks').replaceChildren(...[[0, start], ...line.clips.map((c) => [c.end / line.length, c.m.to])].map(([x, g]) => { const s = el('span', guardName(g)); s.dataset.at = 100 * x; return s; }));
  spread();
  offer();
  haunt();
  try { localStorage.setItem(STORE_KEY, JSON.stringify({ start, ids })); } catch {}
}

function spread() {
  const box = $('#marks'), all = [...box.children], width = box.parentElement.clientWidth, rows = [];
  all.forEach((s) => {
    const half = s.offsetWidth / 2, at = Math.max(half, Math.min(width - half, (parseFloat(s.dataset.at) * width) / 100));
    let row = rows.findIndex((end) => end + 8 < at - half);
    if (row < 0) row = rows.push(0) - 1;
    rows[row] = at + half;
    s.style.left = `${at}px`;
    s.style.top = `${24 + row * 17}px`;
  });
  box.parentElement.style.paddingBottom = `${rows.length * 17 + 3}px`;
}

function offer() {
  const here = last();
  $('#from').textContent = `Next from ${guardName(here)} (${F.guards[here].english})`;
  const order = { cut: 0, rise: 0, thrust: 0, change: 1 }, list = Object.keys(F.guards).filter((g) => F.moves[`${here}-${g}`] || F.moves[`${here}-${g}-back`] || F.routes[`${here}-${g}`]).sort((a, b) => order[F.moves[`${here}-${a}`]?.kind ?? 'change'] - order[F.moves[`${here}-${b}`]?.kind ?? 'change']);
  $('#next').replaceChildren(...list.map((g) => {
    const row = el('div'), route = F.routes[`${here}-${g}`];
    if (route) {
      const b = el('button'), label = el('span', guardName(g));
      label.append(el('small', F.guards[g].english));
      b.append(label, el('i', `Through ${route.slice(0, -1).map((id) => guardName(F.moves[id].to)).join(' → ')}`));
      b.onclick = () => add(...route);
      row.append(b);
      return row;
    }
    const id = F.moves[`${here}-${g}`] ? `${here}-${g}` : `${here}-${g}-back`, m = F.moves[id], b = el('button'), label = el('span', guardName(g));
    label.append(el('small', F.guards[g].english));
    b.append(label, el('i', m.name, m.kind));
    b.title = meaning(m);
    b.onclick = () => add(id);
    row.append(b);
    if (id.split('-').length === 2 && F.moves[`${id}-back`]) {
      const back = el('button', 'Step back', 'back');
      back.setAttribute('aria-label', `${guardName(g)} with a step back`);
      back.onclick = () => add(`${id}-back`);
      row.append(back);
    }
    return row;
  }));
}

function pick() {
  $('#from').textContent = 'Start in which guard?';
  $('#next').replaceChildren(...Object.entries(F.guards).map(([g, x]) => {
    const row = el('div'), b = el('button'), label = el('span', x.name);
    label.append(el('small', x.english));
    b.append(label);
    b.onclick = () => { start = g; ids = []; build(); };
    row.append(b);
    return row;
  }));
}

function add(...more) {
  const from = line.clips.length ? line.clips.at(-1).start : 0;
  ids.push(...more);
  build(true);
  time = Math.max(0, from);
  play();
}

function haunt() {
  ghosts.forEach((g) => scene.remove(g.root));
  ghosts = [];
  if (!man || $('#ghosts').ariaPressed !== 'true') return;
  const look = new THREE.MeshStandardMaterial({ color: '#7d95a8', transparent: true, opacity: 0.3, depthWrite: false });
  let x = 0, y = 0;
  [start, ...ids.map((id) => F.moves[id].to)].slice(0, 9).forEach((g, i) => {
    if (i) { x += F.moves[ids[i - 1]].shift[0]; y += F.moves[ids[i - 1]].shift[1]; }
    const ghost = new Man(clone(man.root)), rest = F.guards[g].f ??= P.decode(F.guards[g]);
    ghost.root.traverse((o) => { if (o.isMesh) { o.material = look; o.castShadow = o.receiveShadow = false; } });
    scene.add(ghost.root);
    ghost.root.updateMatrixWorld(true);
    ghost.pose(P.skeleton(P.moved(P.sample(rest, 0, F.fps), x, y), WEAPON), fix, g, g, 0);
    ghosts.push(ghost);
  });
}

let told = '';
function tell() {
  const c = line.clips.findLast((k) => time >= k.start), key = c && time < c.end + 0.25 ? `${c.id}${c.start}` : 'rest';
  if (told === key + ids.length + start) return;
  told = key + ids.length + start;
  const box = $('#now');
  if (key === 'rest') {
    const g = c ? c.m.to : start;
    box.replaceChildren(el('b', `${guardName(g)}`), el('p', `${F.guards[g].english}. ${F.guards[g].lead === 'L' ? 'Left' : 'Right'} foot forward.${ids.length ? '' : ' Choose the next guard to see him move.'}`));
  } else box.replaceChildren(el('b', `${guardName(c.m.from)} to ${guardName(c.m.to)}: ${WEAPON === 'messer' ? c.m.name : c.m.name.toLowerCase().replace(/^(ober|unter|zorn)hau/, (w) => w[0].toUpperCase() + w.slice(1))}`), el('p', meaning(c.m)));
}

const pause = () => { playing = false; $('#go').textContent = 'Play'; };
const play = () => { playing = true; $('#go').textContent = 'Pause'; };
$('#go').onclick = () => (playing ? pause() : (time >= line.length && (time = 0), play()));
if (!playing) pause();
scrub.oninput = () => { pause(); time = scrub.value * line.length; };
['flow', 'trail', 'ghosts'].forEach((id) => { $(`#${id}`).onclick = (e) => { e.currentTarget.ariaPressed = e.currentTarget.ariaPressed !== 'true'; if (id === 'flow') build(true); if (id === 'ghosts') haunt(); }; });

let distance = 5.4;
function view() {
  const [a, e] = $('#view').value.split(',').map((x) => (x * Math.PI) / 180);
  orbit.target.copy(focus);
  camera.position.set(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(distance).add(focus);
  orbit.update();
}
$('#view').onchange = view;

$('#sets').replaceChildren(...SETS.map(([title, from, list]) => {
  const b = el('button', title);
  b.append(el('span', [from, ...list.map((id) => F.moves[id].to)].map(guardName).join(', ')));
  b.onclick = () => { start = from; ids = [...list]; build(); play(); };
  return b;
}));

const clock = new THREE.Clock();
let rest = 0;
function tick() {
  const d = Math.min(clock.getDelta(), 0.1), w = stage.clientWidth, h = stage.clientHeight;
  if (canvas.dataset.size !== `${w}x${h}`) {
    canvas.dataset.size = `${w}x${h}`;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    distance = Math.max(5.2, 6.4 / camera.aspect);
    view();
    spread();
  }
  if (playing) {
    if (time >= line.length) { rest += d; if (rest > 1.2) { rest = 0; time = 0; } } else { rest = 0; time = Math.min(line.length, time + d * +$('#speed').value); }
  }
  if (!start || !F.guards[start]) { renderer.render(scene, camera); return; }
  const r = P.skeleton(P.numbers(line, time, F.fps), WEAPON), c = line.clips.findLast((k) => time >= k.start), from = c ? c.m.from : start, to = c ? c.m.to : start, s = c ? Math.min(1, (time - c.start) / c.m.length) : 0;
  man.pose(r, fix, from, to, s * s * (3 - 2 * s));
  drawTrail(time);
  const goal = new THREE.Vector3(r.pel[0] + 0.25, 0.85, -r.pel[1]), move = goal.sub(focus).multiplyScalar(playing ? Math.min(1, d * 5) : 1);
  focus.add(move);
  orbit.target.add(move);
  camera.position.add(move);
  orbit.update();
  sun.target.position.copy(focus);
  sun.position.set(focus.x - 2.4, 6, focus.z + 3.4);
  scrub.value = line.length ? time / line.length : 0;
  tell();
  renderer.render(scene, camera);
}

let saved;
try { saved = JSON.parse(localStorage.getItem(STORE_KEY)); } catch {}
const firstGuard = Object.keys(F.guards)[0];
const good = saved && F.guards[saved.start] && saved.ids.every((id, i) => F.moves[id] && F.moves[id].from === (i ? F.moves[saved.ids[i - 1]].to : saved.start));
[start, ids] = good ? [saved.start, saved.ids] : [SETS[0]?.[1] ?? firstGuard, [...(SETS[0]?.[2] ?? [])]];
if (ids.length) start = F.moves[ids[0]].from;

const bytes = Uint8Array.from(atob(window.MAN.glb), (c) => c.charCodeAt(0));
new GLTFLoader().parse(bytes.buffer, '', (gltf) => {
  const first = Object.keys(F.guards)[0];
  gltf.scene.traverse((o) => { if (o.isMesh) Object.assign(o, { castShadow: true, receiveShadow: true, frustumCulled: false }); });
  if (gltf.animations[0]) { const mixer = new THREE.AnimationMixer(gltf.scene); mixer.clipAction(gltf.animations[0]).play(); mixer.setTime(0); }
  man = new Man(gltf.scene);
  scene.add(gltf.scene);
  fix = man.measure(K.frames(P.skeleton(P.sample(P.decode(F.guards[first]), 0, F.fps), WEAPON)), first);
  build();
  renderer.setAnimationLoop(tick);
  document.body.dataset.ready = 1;
  window.oscar = { set: (from, list, t) => { start = from; ids = list; build(); pause(); time = t; }, line: () => line, view: (v) => { $('#view').value = v; view(); }, man };
}, (e) => { $('#now').replaceChildren(el('b', 'Could not load the figure'), el('p', e.message)); });
