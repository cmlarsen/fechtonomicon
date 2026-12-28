import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import P from './pose.js';

const $ = (q) => document.querySelector(q);
const F = window.FLOW, L = window.LEXICON, { K } = P;
const loader = new GLTFLoader();

const canvas = $('canvas'), stage = $('#stage'), scrub = $('#scrub');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
const scene = new THREE.Scene();
scene.background = new THREE.Color('#e4d9c4');
scene.fog = new THREE.Fog('#e4d9c4', 9, 24);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.35;
const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 60);
const orbit = new OrbitControls(camera, canvas);
orbit.maxPolarAngle = 1.6;
orbit.minDistance = 1.1;
orbit.maxDistance = 12;
scene.add(new THREE.HemisphereLight('#fff6e6', '#8d7b62', 1.15));
const sun = new THREE.DirectionalLight('#ffffff', 2.4);
sun.castShadow = true;
sun.shadow.normalBias = 0.02;
sun.shadow.bias = -0.0005;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -3.2, right: 3.2, top: 3.2, bottom: -3.2 });
scene.add(sun, sun.target);

const floor = new THREE.Mesh(new THREE.CircleGeometry(40, 64), new THREE.MeshStandardMaterial({ color: '#d9ccb4', roughness: 1 }));
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);
const ticks = new THREE.BufferGeometry(), marks = [-6, 0, 0, 6, 0, 0, 0, 0, -4, 0, 0, 4];
for (let x = -6; x <= 6; x += 0.5) marks.push(x, 0, x % 1 ? -0.05 : -0.11, x, 0, x % 1 ? 0.05 : 0.11);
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
    this.order = [];
    root.traverse((o) => { if (o.isBone) { this.bones[o.name] = o; this.order.push(o); } });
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
    return UP.clone().multiply(new THREE.Matrix4().set(...f.R[0], f.p[0], ...f.R[1], f.p[1], ...f.R[2], f.p[2], 0, 0, 0, 1))
      .multiply(new THREE.Matrix4().compose(p, q, new THREE.Vector3(1, 1, 1))).multiply(DOWN);
  }
  pose(r, fix, a, b, s) {
    const frames = K.frames(r), want = {};
    Object.entries(frames).forEach(([name, f]) => { const n = plain(name); if (fix[n]) want[n] = world(f).multiply(fix[n]); });
    FINGERS[a].forEach((x, i) => {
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

// Blade path ribbon for isolated strikes/footwork
const TRAIL = 44, SPAN = 0.42;
const ribbon = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, side: THREE.DoubleSide, depthWrite: false, toneMapped: false }));
ribbon.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(TRAIL * 6), 3));
ribbon.geometry.setAttribute('color', new THREE.BufferAttribute(new Float32Array(TRAIL * 8), 4));
ribbon.geometry.setIndex(Array.from({ length: TRAIL - 1 }, (_, i) => [2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2]).flat());
ribbon.frustumCulled = false;
scene.add(ribbon);
const LONG = new THREE.Color('#c8321c'), SHORT = new THREE.Color('#1d4e7a'), FLAT = new THREE.Color('#8f8574');

let soloMan = null, soloFix = null, ghosts = [];
let parryGroup = null, parryMixer = null, parryDuration = 1, parryCache = {};
let activeTab = 'guards', activeItem = null;
let mode = 'guard'; // 'guard' | 'move' | 'parry'
let moveData = null, moveLength = 0, time = 0, playing = true, rest = 0;
let focus = new THREE.Vector3(0, 0.9, 0), distance = 4.6;

function clearGhosts() {
  ghosts.forEach((g) => scene.remove(g.root));
  ghosts = [];
}

function buildGhosts(fromG, toG, shift) {
  clearGhosts();
  if (!soloMan || mode !== 'move' || $('#ghosts').ariaPressed !== 'true') return;
  const matA = new THREE.MeshStandardMaterial({ color: '#6b8e78', transparent: true, opacity: 0.24, depthWrite: false });
  const matB = new THREE.MeshStandardMaterial({ color: '#8a6b52', transparent: true, opacity: 0.24, depthWrite: false });
  [[fromG, 0, 0, matA], [toG, shift[0], shift[1], matB]].forEach(([g, x, y, mat]) => {
    const gh = new Man(clone(soloMan.root));
    const restF = F.guards[g].f ??= P.decode(F.guards[g]);
    gh.root.traverse((o) => { if (o.isMesh) { o.material = mat; o.castShadow = o.receiveShadow = false; } });
    scene.add(gh.root);
    gh.root.updateMatrixWorld(true);
    gh.pose(P.skeleton(P.moved(P.sample(restF, 0, F.fps), x, y), 'messer'), soloFix, g, g, 0);
    ghosts.push(gh);
  });
}

function swordAt(fArr, tSec) {
  const p = P.sample(fArr, tSec, F.fps);
  const R = K.fromQuat([...p.slice(20, 24)]), c = [...p.slice(43, 46)];
  return { a: K.add(c, K.mul(K.col(R, 2), 0.25)), b: K.add(c, K.mul(K.col(R, 2), 0.75)), edge: K.col(R, 0) };
}

function drawTrail(tSec) {
  ribbon.visible = mode === 'move' && $('#trail').ariaPressed === 'true' && !!moveData;
  if (!ribbon.visible) return;
  const pos = ribbon.geometry.attributes.position, col = ribbon.geometry.attributes.color;
  const S = Array.from({ length: TRAIL }, (_, i) => swordAt(moveData.f, Math.max(0, tSec - (SPAN * i) / (TRAIL - 1))));
  S.forEach((s, i) => {
    const o = S[Math.min(i + 1, TRAIL - 1)];
    const v = K.sub(i < TRAIL - 1 ? s.b : S[i - 1].b, i < TRAIL - 1 ? o.b : s.b);
    const sp = (K.len(v) * (TRAIL - 1)) / SPAN;
    const lead = sp > 0.01 ? K.dot(K.unit(v), s.edge) : 0;
    const tone = Math.abs(lead) < 0.6 ? FLAT : lead > 0 ? LONG : SHORT;
    const fade = Math.min(1, sp / 4.5) * (1 - i / (TRAIL - 1)) * 0.78;
    pos.setXYZ(2 * i, s.a[0], s.a[2], -s.a[1]);
    pos.setXYZ(2 * i + 1, s.b[0], s.b[2], -s.b[1]);
    col.setXYZW(2 * i, tone.r, tone.g, tone.b, 0);
    col.setXYZW(2 * i + 1, tone.r, tone.g, tone.b, fade);
  });
  pos.needsUpdate = col.needsUpdate = true;
}

function setCamera(targetVec, dist) {
  focus.copy(targetVec);
  if (dist) distance = dist;
  const [a, e] = $('#view').value.split(',').map((x) => (x * Math.PI) / 180);
  orbit.target.copy(focus);
  camera.position.set(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(distance).add(focus);
  orbit.update();
}
$('#view').onchange = () => setCamera(focus, distance);

function loadParryScript(playId) {
  return new Promise((resolve, reject) => {
    if (window._GLBS[playId]) return resolve(window._GLBS[playId]);
    const s = document.createElement('script');
    s.src = `data/parries/${playId}.js`;
    s.onload = () => (window._GLBS[playId] ? resolve(window._GLBS[playId]) : reject(new Error('GLB missing')));
    s.onerror = () => reject(new Error(`Failed to load data/parries/${playId}.js`));
    document.head.appendChild(s);
  });
}

async function showParry(item) {
  mode = 'parry';
  clearGhosts();
  ribbon.visible = false;
  if (soloMan) soloMan.root.visible = false;
  if (parryGroup) parryGroup.visible = false;
  $('#hud-title').textContent = `Loading 3D bind: ${item.name}…`;
  try {
    let entry = parryCache[item.play];
    if (!entry) {
      const b64 = await loadParryScript(item.play);
      const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
      const gltf = await new Promise((res, rej) => loader.parse(bytes.buffer, '', res, rej));
      gltf.scene.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; } });
      scene.add(gltf.scene);
      const mixer = new THREE.AnimationMixer(gltf.scene);
      const clip = gltf.animations[0];
      const action = clip ? mixer.clipAction(clip) : null;
      if (action) action.play();
      const box = new THREE.Box3().setFromObject(gltf.scene);
      const center = box.getCenter(new THREE.Vector3());
      entry = { group: gltf.scene, mixer, duration: clip ? clip.duration : 1, center: new THREE.Vector3(center.x, 0.95, center.z) };
      parryCache[item.play] = entry;
    }
    parryGroup = entry.group;
    parryMixer = entry.mixer;
    parryDuration = entry.duration;
    parryGroup.visible = true;
    time = 0; rest = 0; playing = true;
    $('#go').textContent = 'Pause';
    setCamera(entry.center, 5.4);
    $('#hud-title').textContent = `${item.name} (${item.english})`;
    $('#hud-sub').textContent = item.hud;
  } catch (err) {
    $('#hud-title').textContent = 'Could not load 3D bind';
    $('#hud-sub').textContent = err.message;
  }
}

function selectItem(item) {
  activeItem = item;
  document.querySelectorAll('#list button').forEach((b) => b.classList.toggle('active', b.dataset.id === item.id));
  $('#item-name').textContent = `${item.name} — ${item.english}`;
  $('#item-meta').textContent = item.source;
  $('#ref-cap').textContent = item.plateCaption || item.source;
  const qDe = $('#ref-de'), qEn = $('#ref-en');
  if (item.quoteDe) {
    qDe.classList.remove('hide');
    qDe.innerHTML = `<span class="q-lbl">Original German (${item.source})</span>“${item.quoteDe}”`;
  } else { qDe.classList.add('hide'); }
  if (item.quoteEn) {
    qEn.classList.remove('hide');
    qEn.innerHTML = `<span class="q-lbl">English translation</span>“${item.quoteEn}”`;
  } else { qEn.classList.add('hide'); }
  $('#ref-desc').textContent = item.desc;

  const img = $('#ref-img'), vid = $('#ref-vid');
  if (item.video) {
    img.classList.add('hide');
    vid.classList.remove('hide');
    vid.src = item.video;
    vid.currentTime = 0;
    vid.play().catch(() => {});
  } else if (item.plate) {
    vid.pause(); vid.classList.add('hide');
    img.classList.remove('hide');
    img.src = item.plate;
  } else {
    vid.pause(); vid.classList.add('hide'); img.classList.add('hide');
  }

  const isGuard = item.kind === 'guard';
  const isParry = item.kind === 'parry';
  $('#go').classList.toggle('hide', isGuard);
  $('#scrub-wrap').classList.toggle('hide', isGuard);
  $('#speed').classList.toggle('hide', isGuard);
  $('#trail').classList.toggle('hide', isGuard || isParry);
  $('#ghosts').classList.toggle('hide', isGuard || isParry);

  if (isParry) {
    showParry(item);
    return;
  }

  if (parryGroup) parryGroup.visible = false;
  if (soloMan) soloMan.root.visible = true;

  if (isGuard) {
    mode = 'guard';
    clearGhosts();
    ribbon.visible = false;
    moveData = null;
    const g = F.guards[item.guard];
    g.f ??= P.decode(g);
    const r = P.skeleton(P.sample(g.f, 0, F.fps), 'messer');
    if (soloMan) soloMan.pose(r, soloFix, item.guard, item.guard, 0);
    setCamera(new THREE.Vector3(r.pel[0], 1.0, -r.pel[1]), 5.2);
    $('#hud-title').textContent = `${item.name} (${item.english})`;
    $('#hud-sub').textContent = item.hud;
  } else {
    mode = 'move';
    moveData = F.moves[item.move];
    moveData.f ??= P.decode(moveData);
    moveLength = moveData.length;
    time = 0; rest = 0; playing = true;
    $('#go').textContent = 'Pause';
    buildGhosts(moveData.from, moveData.to, moveData.shift);
    setCamera(new THREE.Vector3(moveData.shift[0] * 0.5, 1.0, -moveData.shift[1] * 0.5), 5.6);
    $('#hud-title').textContent = `${item.name} (${item.english})`;
    $('#hud-sub').textContent = item.hud;
  }
}

function renderList(tab) {
  activeTab = tab;
  document.querySelectorAll('.tabs button').forEach((b) => { b.ariaPressed = b.dataset.tab === tab ? 'true' : 'false'; });
  const items = L[tab] || [];
  const box = $('#list');
  box.replaceChildren(...items.map((it) => {
    const b = document.createElement('button');
    b.dataset.id = it.id;
    const top = document.createElement('div'); top.className = 'row-top';
    const title = document.createElement('b'); title.textContent = it.name;
    const tag = document.createElement('span'); tag.className = 'tag'; tag.textContent = it.badge;
    top.append(title, tag);
    const sm = document.createElement('small'); sm.textContent = it.english;
    b.append(top, sm);
    b.onclick = () => selectItem(it);
    return b;
  }));
  if (items.length) selectItem(items[0]);
}

document.querySelectorAll('.tabs button').forEach((b) => { b.onclick = () => renderList(b.dataset.tab); });
$('#toggle-ref').onclick = (e) => {
  const on = e.currentTarget.ariaPressed !== 'true';
  e.currentTarget.ariaPressed = on ? 'true' : 'false';
  $('#stage-wrap').classList.toggle('with-ref', on);
};
$('#go').onclick = () => {
  playing = !playing;
  $('#go').textContent = playing ? 'Pause' : 'Play';
  const vid = $('#ref-vid');
  if (mode === 'parry' && !vid.classList.contains('hide')) { playing ? vid.play().catch(() => {}) : vid.pause(); }
};
scrub.oninput = () => {
  playing = false; $('#go').textContent = 'Play';
  const dur = mode === 'parry' ? parryDuration : moveLength;
  time = +scrub.value * dur;
  const vid = $('#ref-vid');
  if (mode === 'parry' && vid.duration) { vid.pause(); vid.currentTime = Math.min(vid.duration, +scrub.value * vid.duration); }
};
$('#trail').onclick = (e) => { e.currentTarget.ariaPressed = e.currentTarget.ariaPressed !== 'true' ? 'true' : 'false'; };
$('#ghosts').onclick = (e) => {
  e.currentTarget.ariaPressed = e.currentTarget.ariaPressed !== 'true' ? 'true' : 'false';
  if (mode === 'move' && moveData) buildGhosts(moveData.from, moveData.to, moveData.shift);
};

const clock = new THREE.Clock();
function tick() {
  const d = Math.min(clock.getDelta(), 0.1), w = stage.clientWidth, h = stage.clientHeight;
  if (canvas.dataset.size !== `${w}x${h}`) {
    canvas.dataset.size = `${w}x${h}`;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    setCamera(focus, distance);
  }
  const spd = +$('#speed').value;
  if (mode === 'move' && soloMan && moveData) {
    if (playing) {
      if (time >= moveLength) { rest += d; if (rest > 0.9) { rest = 0; time = 0; } }
      else { rest = 0; time = Math.min(moveLength, time + d * spd); }
    }
    const r = P.skeleton(P.sample(moveData.f, time, F.fps), 'messer');
    const s = moveLength > 0 ? Math.min(1, time / moveLength) : 0;
    soloMan.pose(r, soloFix, moveData.from, moveData.to, s * s * (3 - 2 * s));
    drawTrail(time);
    scrub.value = moveLength ? time / moveLength : 0;
    $('#tlabel').textContent = `${time.toFixed(2)} / ${moveLength.toFixed(2)}s`;
  } else if (mode === 'parry' && parryMixer) {
    if (playing) {
      if (time >= parryDuration) { rest += d; if (rest > 0.9) { rest = 0; time = 0; } }
      else { rest = 0; time = Math.min(parryDuration, time + d * spd); }
    }
    parryMixer.setTime(time);
    scrub.value = parryDuration ? time / parryDuration : 0;
    $('#tlabel').textContent = `${time.toFixed(2)} / ${parryDuration.toFixed(2)}s`;
  }
  sun.target.position.copy(focus);
  sun.position.set(focus.x - 2.4, 6, focus.z + 3.4);
  orbit.update();
  renderer.render(scene, camera);
}

const bytes = Uint8Array.from(atob(window.MAN.glb), (c) => c.charCodeAt(0));
loader.parse(bytes.buffer, '', (gltf) => {
  const first = Object.keys(F.guards)[0];
  gltf.scene.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; } });
  if (gltf.animations[0]) { const mixer = new THREE.AnimationMixer(gltf.scene); mixer.clipAction(gltf.animations[0]).play(); mixer.setTime(0); }
  soloMan = new Man(gltf.scene);
  scene.add(gltf.scene);
  soloFix = soloMan.measure(K.frames(P.skeleton(P.sample(P.decode(F.guards[first]), 0, F.fps), 'messer')), first);
  renderList('guards');
  renderer.setAnimationLoop(tick);
  document.body.dataset.ready = '1';
}, (err) => {
  $('#hud-title').textContent = 'Could not load 3D figure';
  $('#hud-sub').textContent = String(err?.message || err);
});
