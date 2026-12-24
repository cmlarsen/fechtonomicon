import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const $ = (q) => document.querySelector(q);
const canvas = $('canvas'), stage = $('#stage'), video = $('video'), scrub = $('#scrub');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
const scene = new THREE.Scene();
scene.background = new THREE.Color('#e4d9c4');
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.35;
const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 60);
const orbit = new OrbitControls(camera, canvas);
orbit.maxPolarAngle = 1.62;
scene.add(new THREE.HemisphereLight('#fff6e6', '#8d7b62', 1.1));
const sun = new THREE.DirectionalLight('#ffffff', 2.4);
sun.position.set(-3, 6, 4);
sun.castShadow = true;
sun.shadow.normalBias = 0.02;
sun.shadow.bias = -0.0005;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 });
scene.add(sun, sun.target);
const floor = new THREE.Mesh(new THREE.CircleGeometry(12, 64), new THREE.MeshStandardMaterial({ color: '#d9ccb4', roughness: 1 }));
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);

const glow = (draw) => {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  g.translate(64, 64);
  draw(g);
  return new THREE.CanvasTexture(c);
};
const halo = (g, inner, outer) => {
  const r = g.createRadialGradient(0, 0, 0, 0, 0, 62);
  r.addColorStop(0, inner);
  r.addColorStop(0.25, outer);
  r.addColorStop(1, outer.replace(/[^,]+$/, '0)'));
  g.fillStyle = r;
  g.fillRect(-64, -64, 128, 128);
};
const starMap = glow((g) => {
  halo(g, 'rgba(255,250,225,1)', 'rgba(255,190,80,.45)');
  g.fillStyle = 'rgba(255,248,220,.95)';
  for (let i = 0; i < 8; i++) {
    g.rotate(Math.PI / 4);
    g.beginPath();
    g.moveTo(-3, 0);
    g.lineTo(0, i % 2 ? 40 : 62);
    g.lineTo(3, 0);
    g.fill();
  }
});
const bodyMap = glow((g) => {
  halo(g, 'rgba(200,40,20,.9)', 'rgba(200,40,20,.4)');
  g.strokeStyle = 'rgba(200,40,20,.9)';
  g.lineWidth = 5;
  g.beginPath();
  g.arc(0, 0, 50, 0, 7);
  g.stroke();
});
const SPARKS = 26, FLASH = 0.14, LIFE = 0.3;
const random = (seed) => () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

function effect(hit, i) {
  const at = new THREE.Vector3(hit.at[0], hit.at[2], -hit.at[1]), steel = hit.kind === 'steel', size = Math.min(1, 0.45 + 0.45 * hit.impulse);
  const flash = new THREE.Sprite(new THREE.SpriteMaterial({ map: steel ? starMap : bodyMap, transparent: true, depthTest: false, toneMapped: false }));
  flash.position.copy(at);
  flash.material.rotation = i;
  const group = new THREE.Group();
  group.add(flash);
  const next = random(i * 7919 + 17), flights = [];
  let lines;
  if (steel) {
    for (let k = 0; k < SPARKS; k++) {
      const d = new THREE.Vector3(next() - 0.5, next() * 0.9 - 0.25, next() - 0.5).normalize();
      flights.push({ v: d.multiplyScalar((1.2 + 2.4 * next()) * size), life: LIFE * (0.45 + 0.55 * next()) });
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(SPARKS * 6), 3));
    lines = new THREE.LineSegments(geometry, new THREE.LineBasicMaterial({ color: '#e06a00', transparent: true, toneMapped: false }));
    lines.frustumCulled = false;
    group.add(lines);
  }
  const place = (f, t, out, o) => {
    out[o] = at.x + f.v.x * t;
    out[o + 1] = Math.max(0.01, at.y + f.v.y * t - 4.9 * t * t);
    out[o + 2] = at.z + f.v.z * t;
  };
  return {
    group,
    update(time) {
      const t = time - hit.t;
      group.visible = t >= 0 && t < LIFE;
      if (!group.visible) return;
      const f = Math.max(0, 1 - t / FLASH);
      flash.visible = f > 0;
      flash.material.opacity = f;
      flash.scale.setScalar((steel ? 0.5 * (0.6 + 0.4 * f) : 0.34 * (1.5 - f)) * size);
      if (!lines) return;
      const p = lines.geometry.attributes.position;
      flights.forEach((s, k) => {
        const u = Math.min(t, s.life), tail = t < s.life ? Math.max(0, u - 0.018) : u;
        place(s, u, p.array, k * 6);
        place(s, tail, p.array, k * 6 + 3);
      });
      p.needsUpdate = true;
      lines.material.opacity = 1 - (t / LIFE) ** 2;
    },
  };
}

let audio;
function ring(hit) {
  if (!audio) return;
  const now = audio.currentTime, loud = Math.min(1, 0.35 + 0.6 * hit.impulse), out = audio.createGain();
  out.gain.value = 0.2 * loud;
  out.connect(audio.destination);
  const tones = hit.kind === 'steel' ? [[1180, 0.5, 0.16], [2310, 0.8, 0.12], [3720, 0.6, 0.09], [5480, 0.4, 0.05], [7900, 0.25, 0.03]] : [[95, 1.6, 0.05], [140, 0.6, 0.03]];
  tones.forEach(([pitch, level, decay]) => {
    const o = audio.createOscillator(), g = audio.createGain();
    o.frequency.value = pitch;
    g.gain.setValueAtTime(level, now);
    g.gain.exponentialRampToValueAtTime(0.0001, now + decay * 7);
    o.connect(g).connect(out);
    o.start(now);
    o.stop(now + decay * 7);
  });
}

const waiting = {}, loaded = {};
let current, playing = true, time = 0;
const center = new THREE.Vector3(0, 0.95, 0);
let distance = 7;

window.GLB = (id, text) => {
  const bytes = Uint8Array.from(atob(text), (c) => c.charCodeAt(0));
  new GLTFLoader().parse(bytes.buffer, '', (gltf) => {
    gltf.scene.traverse((o) => {
      if (o.isMesh) Object.assign(o, { castShadow: true, receiveShadow: true, frustumCulled: false });
    });
    waiting[id](gltf);
  }, (e) => { $('#t').textContent = `Could not load ${id}: ${e.message}`; });
};

const load = (id) => (loaded[id] ??= new Promise((done) => {
  waiting[id] = done;
  const s = document.createElement('script');
  s.src = `data/${id}.js`;
  s.onerror = () => { delete loaded[id]; s.remove(); $('#t').textContent = `Could not load ${id}. Press its button to try again.`; };
  document.head.append(s);
}));

function view(azimuth, elevation = 9) {
  const a = (azimuth * Math.PI) / 180, e = (elevation * Math.PI) / 180;
  orbit.target.copy(center);
  camera.position.set(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(distance).add(center);
  orbit.update();
}

function frame(motion) {
  const box = new THREE.Box3(), p = new THREE.Vector3();
  for (let i = 0; i <= 10; i++) {
    motion.mixer.setTime((motion.length * i) / 10);
    motion.root.updateMatrixWorld(true);
    motion.root.traverse((o) => { if (o.isBone) box.expandByPoint(o.getWorldPosition(p)); });
  }
  box.getCenter(center);
  center.y = Math.max(0.95, box.max.y / 2);
  const wide = box.max.x - box.min.x + 2;
  distance = Math.max(wide / camera.aspect, box.max.y + 0.5) / (2 * Math.tan((camera.fov * Math.PI) / 360)) + 0.6;
  sun.target.position.copy(center);
  sun.position.set(center.x - 3, 6, center.z + 4);
}

async function show(m) {
  document.querySelectorAll('nav button').forEach((b) => b.classList.toggle('on', b.dataset.id === m.id));
  location.hash = m.id;
  $('#t').textContent = `Loading ${m.strike}, take ${m.take} …`;
  const gltf = await load(m.id);
  if (location.hash.slice(1) !== m.id) return;
  if (current) scene.remove(current.root, ...current.effects.map((e) => e.group));
  const mixer = new THREE.AnimationMixer(gltf.scene);
  gltf.animations.forEach((a) => mixer.clipAction(a).play());
  current = { ...m, root: gltf.scene, mixer, length: Math.max(...gltf.animations.map((a) => a.duration)), effects: (m.impacts ?? []).map(effect) };
  scene.add(gltf.scene, ...current.effects.map((e) => e.group));
  $('#marks').replaceChildren(...(m.impacts ?? []).map((hit) => {
    const b = document.createElement('button'), what = `${hit.kind === 'steel' ? 'Steel on steel' : 'Blade on body'}, ${hit.t.toFixed(2)} s, ${hit.impulse.toFixed(1)} N·s (simulated)`;
    b.className = hit.kind;
    b.style.left = `${(100 * hit.t) / current.length}%`;
    b.title = what;
    b.setAttribute('aria-label', what);
    b.onclick = () => { pause(); time = Math.min(hit.t + 0.012, current.length); };
    return b;
  }));
  frame(current);
  view(m.azimuth);
  time = 0;
  if (video) video.src = `data/${m.id}-video.mp4`;
  const title = document.createElement('b'), clip = document.createElement('p'), notes = document.createElement('details'), sum = document.createElement('summary'), note = document.createElement('p');
  title.textContent = `${m.strike}, take ${m.take}`;
  clip.textContent = m.clip;
  note.textContent = [].concat(m.note).join(' ');
  sum.textContent = 'Notes: what is inferred';
  notes.append(sum, note);
  $('#t').replaceChildren(title, clip, notes);
  document.body.dataset.ready = m.id;
}

const groups = new Map();
window.MOTIONS.forEach((m) => groups.set(m.strike, [...(groups.get(m.strike) ?? []), m]));
groups.forEach((items, strike) => {
  const row = document.createElement('div'), name = document.createElement('span');
  name.textContent = strike;
  row.append(name, ...items.map((m) => {
    const b = document.createElement('button');
    b.textContent = m.take;
    b.dataset.id = m.id;
    b.setAttribute('aria-label', `${strike}, take ${m.take}`);
    b.onclick = () => show(m);
    return b;
  }));
  $('#list').append(row);
});

const pause = () => { playing = false; $('#play').textContent = 'Play'; };
const toggle = (q, value) => { $(q).classList.toggle('on', value); $(q).setAttribute('aria-pressed', value); return value; };
let slow = true, sound = false;
$('#slow').onclick = () => { slow = toggle('#slow', !slow); };
$('#snd').onclick = () => { sound = toggle('#snd', !sound); if (sound) { audio ??= new AudioContext(); audio.resume(); } };
$('#play').onclick = () => { playing = !playing; $('#play').textContent = playing ? 'Pause' : 'Play'; };
scrub.oninput = () => { pause(); if (current) time = scrub.value * current.length; };
document.querySelectorAll('[data-az]').forEach((b) => { b.onclick = () => view(+b.dataset.az); });
$('#close').onclick = () => {
  const hits = current?.impacts ?? [];
  if (!hits.length) return;
  const hit = hits.reduce((a, b) => (Math.abs(b.t - time) < Math.abs(a.t - time) ? b : a));
  const way = camera.position.clone().sub(orbit.target).normalize();
  orbit.target.set(hit.at[0], hit.at[2], -hit.at[1]);
  camera.position.copy(orbit.target).addScaledVector(way, 2.2);
  orbit.update();
  time = playing ? Math.max(0, hit.t - 0.3) : hit.t + 0.012;
};
if (video) $('#vid').onclick = () => { video.hidden = !video.hidden; $('#vid').classList.toggle('on', !video.hidden); };

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const d = Math.min(clock.getDelta(), 0.1);
  const w = stage.clientWidth, h = stage.clientHeight;
  if (canvas.dataset.size !== `${w}x${h}`) {
    canvas.dataset.size = `${w}x${h}`;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  if (current) {
    if (playing) {
      const near = slow && (current.impacts ?? []).some((hit) => time > hit.t - 0.05 && time < hit.t + 0.16);
      const step = d * +$('#speed').value * (near ? 0.2 : 1);
      if (sound) (current.impacts ?? []).forEach((hit) => { if (hit.t > time && hit.t <= time + step) ring(hit); });
      time = (time + step) % (current.length + 0.6);
    }
    const t = Math.min(time, current.length - 1e-4);
    current.mixer.setTime(t);
    current.effects.forEach((e) => e.update(t));
    scrub.value = t / current.length;
    $('#time').textContent = `${t.toFixed(2)} s`;
    if (video && !video.hidden && !video.seeking && Math.abs(video.currentTime - t) > 0.02) video.currentTime = t;
  }
  renderer.render(scene, camera);
});

const first = window.MOTIONS.find((m) => m.id === location.hash.slice(1)) ?? window.MOTIONS[0];
if (first) show(first);
