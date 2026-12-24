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
  const gltf = await load(m.id);
  if (location.hash.slice(1) !== m.id) return;
  if (current) scene.remove(current.root);
  const mixer = new THREE.AnimationMixer(gltf.scene);
  gltf.animations.forEach((a) => mixer.clipAction(a).play());
  current = { ...m, root: gltf.scene, mixer, length: Math.max(...gltf.animations.map((a) => a.duration)) };
  scene.add(gltf.scene);
  frame(current);
  view(m.azimuth);
  time = 0;
  video.src = `data/${m.id}-video.mp4`;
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

$('#play').onclick = () => { playing = !playing; $('#play').textContent = playing ? 'Pause' : 'Play'; };
scrub.oninput = () => { playing = false; $('#play').textContent = 'Play'; if (current) time = scrub.value * current.length; };
document.querySelectorAll('[data-az]').forEach((b) => { b.onclick = () => view(+b.dataset.az); });
$('#vid').onclick = () => { video.hidden = !video.hidden; $('#vid').classList.toggle('on', !video.hidden); };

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
    if (playing) time = (time + d * +$('#speed').value) % (current.length + 0.6);
    const t = Math.min(time, current.length - 1e-4);
    current.mixer.setTime(t);
    scrub.value = t / current.length;
    $('#time').textContent = `${t.toFixed(2)} s`;
    if (!video.hidden && !video.seeking && Math.abs(video.currentTime - t) > 0.02) video.currentTime = t;
  }
  renderer.render(scene, camera);
});

const first = window.MOTIONS.find((m) => m.id === location.hash.slice(1)) ?? window.MOTIONS[0];
if (first) show(first);
