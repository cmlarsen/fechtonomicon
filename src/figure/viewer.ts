import * as THREE from 'three';
import { decodePose, decodeRig, type Figure, mixFigures, type Rig, skin } from './rig';
import type { FigureScene, RigData, SwordZone } from './types';

// The colours are picked by eye against the parchment, so three.js must not convert them.
THREE.ColorManagement.enabled = false;

type RGB = [number, number, number];

/** By material number: body, dark of the face, blade, steel, grip, true edge, right side, left side. */
const COLORS: RGB[] = [
  [0.8, 0.67, 0.52],
  [0.24, 0.18, 0.14],
  [0.7, 0.71, 0.74],
  [0.22, 0.22, 0.24],
  [0.36, 0.17, 0.11],
  [0.86, 0.06, 0.06],
  [0.14, 0.56, 0.22],
  [0.14, 0.36, 0.84],
];
const SECOND_BODY: RGB = [0.43, 0.53, 0.65];
const HIGHLIGHT: RGB = [0.5, 0.12, 0.17];
const FADED: RGB = [0.87, 0.79, 0.66];
const TRUE_EDGE = 5;

const FOV = 26;
const HALF_TAN = Math.tan((FOV / 2) * (Math.PI / 180));
const REST = { yaw: 0, pitch: 0.17, zoom: 1 };
const SWORD_REST = { yaw: 0, pitch: 0.3, zoom: 1 };
const MIN_PITCH = -0.1;
const MAX_PITCH = 1.5;
const MAX_ZOOM = 5;
const POSE_MS = 750;
const RESET_MS = 450;

const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));
const ease = (t: number) => t * t * (3 - 2 * t);

export interface FigureViewer {
  show(scene: FigureScene): void;
  /** Turn the camera around the figure. Pixels of finger or mouse travel. */
  turn(dx: number, dy: number): void;
  /** Slide the view sideways and up or down. */
  slide(dx: number, dy: number): void;
  zoom(factor: number): void;
  reset(): void;
  dispose(): void;
}

interface ViewerOptions {
  canvas: HTMLCanvasElement;
  rig: RigData;
  /** Called when the view leaves its starting angle, and when it is back. */
  onMoved?: (moved: boolean) => void;
}

const isHighlighted = (rig: Rig, zone: SwordZone, i: number) => {
  switch (zone) {
    case 'point':
      return rig.zone[i] === 5 && rig.sword[i * 3 + 1] > 0.99;
    case 'weak':
      return rig.zone[i] === 5;
    case 'strong':
      return rig.zone[i] === 4;
    case 'cross':
      return rig.zone[i] === 2;
    case 'pommel':
      return rig.zone[i] === 3;
    case 'trueEdge':
      return rig.material[i] === TRUE_EDGE;
    case 'falseEdge':
      return false; // drawn as a separate strip
  }
};

function makeMesh(rig: Rig, index: Uint16Array, material: THREE.Material) {
  const geometry = new THREE.BufferGeometry();
  const size = rig.vertexCount * 3;
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(size), 3));
  geometry.setAttribute('color', new THREE.BufferAttribute(new Float32Array(size), 3));
  const mesh = new THREE.Mesh(geometry, material);
  mesh.castShadow = true;
  mesh.frustumCulled = false;
  return mesh;
}

const array = (mesh: THREE.Mesh, name: string) =>
  mesh.geometry.getAttribute(name).array as Float32Array;

function paint(rig: Rig, mesh: THREE.Mesh, body: RGB, zone?: SwordZone) {
  const out = array(mesh, 'color');
  for (let i = 0; i < rig.vertexCount; i++) {
    const m = rig.material[i];
    const base = m ? COLORS[m] : body;
    const light = m ? 1 : 1 - (0.8 * rig.shade[i]) / 255;
    const on = !zone || isHighlighted(rig, zone, i);
    for (let j = 0; j < 3; j++) {
      const c = base[j] * light;
      out[i * 3 + j] = !zone ? c : on ? HIGHLIGHT[j] : c * 0.28 + FADED[j] * 0.72;
    }
  }
  mesh.geometry.getAttribute('color').needsUpdate = true;
}

function trianglesWhere(rig: Rig, test: (vertex: number) => boolean) {
  const out: number[] = [];
  for (let i = 0; i < rig.index.length; i += 3) {
    if (test(rig.index[i])) out.push(rig.index[i], rig.index[i + 1], rig.index[i + 2]);
  }
  return new Uint16Array(out);
}

function addLights(scene: THREE.Scene) {
  scene.add(new THREE.HemisphereLight(0xfffaf0, 0x9c8360, 0.78 * Math.PI));
  const key = new THREE.DirectionalLight(0xfff4e2, 0.62 * Math.PI);
  key.position.set(-2.4, 4.6, 3);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.radius = 5;
  key.shadow.bias = -0.002;
  Object.assign(key.shadow.camera, { left: -2.6, right: 2.6, top: 2.6, bottom: -2.6 });
  scene.add(key);
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(9, 9),
    new THREE.ShadowMaterial({ opacity: 0.2 })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);
  return floor;
}

/** The sword alone, lying with its point to the right, and a strip over its false edge (the mirror image of the marked true edge). */
function makeSword(rig: Rig, material: THREE.Material) {
  const sword = makeMesh(
    rig,
    trianglesWhere(rig, (i) => rig.zone[i] > 0),
    material
  );
  array(sword, 'position').set(rig.sword);
  sword.geometry.computeVertexNormals();
  const strip = new THREE.BufferGeometry();
  strip.setIndex(
    new THREE.BufferAttribute(
      trianglesWhere(rig, (i) => rig.material[i] === TRUE_EDGE),
      1
    )
  );
  const mirrored = rig.sword.map((v, i) => (i % 3 ? v : -v));
  strip.setAttribute('position', new THREE.BufferAttribute(mirrored, 3));
  const falseEdge = new THREE.Mesh(
    strip,
    new THREE.MeshBasicMaterial({ color: 0x801f2b, side: THREE.DoubleSide })
  );
  const group = new THREE.Group();
  group.add(sword, falseEdge);
  group.rotation.z = -Math.PI / 2;
  return { group, sword, falseEdge };
}

const reducedMotion = () => window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

export function createFigureViewer({ canvas, rig: data, onMoved }: ViewerOptions): FigureViewer {
  const rig = decodeRig(data);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.shadowMap.autoUpdate = false;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(FOV, 1, 0.05, 40);
  const floor = addLights(scene);
  const material = new THREE.MeshPhongMaterial({
    vertexColors: true,
    side: THREE.DoubleSide,
    shininess: 14,
    specular: 0x15120f,
  });
  const men = [makeMesh(rig, rig.index, material), makeMesh(rig, rig.index, material)];
  paint(rig, men[0], COLORS[0]);
  paint(rig, men[1], SECOND_BODY);
  const { group: swordGroup, sword, falseEdge } = makeSword(rig, material);
  scene.add(...men, swordGroup);

  let figures: Figure[] = [];
  let showsSword = false;
  let rest = REST;
  let box = new THREE.Box3();
  const view = { ...REST, at: new THREE.Vector3() };
  let moved = false;
  let frame = 0;
  let dirty = false;
  let animation: ((now: number) => boolean) | null = null;

  const draw = () => {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    if (!w || !h) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(w * ratio) || canvas.height !== Math.round(h * ratio)) {
      renderer.setPixelRatio(1);
      renderer.setSize(Math.round(w * ratio), Math.round(h * ratio), false);
    }
    const size = box.getSize(new THREE.Vector3());
    // Wide enough for the long side at any angle, without backing off as far as a full circle would need.
    const halfWidth = Math.hypot(size.x, size.z * 0.6) / 2;
    const fitHeight = ((size.y / 2) * 1.16) / HALF_TAN;
    const fitWidth = (halfWidth * 1.08) / HALF_TAN / (w / h);
    const distance = (Math.max(fitHeight, fitWidth) + (showsSword ? 0 : 0.35)) / view.zoom;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    camera.position.set(
      view.at.x + distance * Math.sin(view.yaw) * Math.cos(view.pitch),
      view.at.y + distance * Math.sin(view.pitch),
      view.at.z + distance * Math.cos(view.yaw) * Math.cos(view.pitch)
    );
    camera.lookAt(view.at);
    renderer.render(scene, camera);
  };

  const tick = (now: number) => {
    frame = 0;
    dirty = false;
    if (animation && !animation(now)) animation = null;
    draw();
    if (animation || dirty) redraw();
  };
  const redraw = () => {
    dirty = true;
    if (!frame) frame = requestAnimationFrame(tick);
  };

  const animate = (ms: number, step: (t: number) => void) => {
    const length = reducedMotion() ? 0 : ms;
    let start = -1;
    animation = (now) => {
      if (start < 0) start = now;
      const t = length ? Math.min(1, (now - start) / length) : 1;
      step(ease(t));
      return t < 1;
    };
    redraw();
  };

  const setMoved = (next: boolean) => {
    if (moved === next) return;
    moved = next;
    onMoved?.(next);
  };

  const centre = () => box.getCenter(new THREE.Vector3());

  /** Bring the camera back to its starting angle, from wherever it is. */
  const homeward = () => {
    const from = { ...view, at: view.at.clone() };
    // Take the short way round after several turns.
    const yaw = rest.yaw + Math.PI * 2 * Math.round((from.yaw - rest.yaw) / (Math.PI * 2));
    return (t: number) => {
      view.yaw = t >= 1 ? rest.yaw : THREE.MathUtils.lerp(from.yaw, yaw, t);
      view.pitch = THREE.MathUtils.lerp(from.pitch, rest.pitch, t);
      view.zoom = THREE.MathUtils.lerp(from.zoom, rest.zoom, t);
      view.at.lerpVectors(from.at, centre(), t);
    };
  };

  const place = (next: Figure[]) => {
    figures = next;
    men.forEach((mesh, i) => {
      mesh.visible = !!next[i];
      if (!next[i]) return;
      skin(rig, next[i], array(mesh, 'position'));
      mesh.geometry.getAttribute('position').needsUpdate = true;
      mesh.geometry.computeVertexNormals();
    });
    renderer.shadowMap.needsUpdate = true;
  };

  const boundsOf = (next: Figure[]) => {
    const out = new THREE.Box3();
    const points = new Float32Array(rig.vertexCount * 3);
    for (const figure of next) {
      skin(rig, figure, points);
      out.union(new THREE.Box3().setFromArray(points));
    }
    return out;
  };

  const setMode = (toSword: boolean) => {
    showsSword = toSword;
    rest = toSword ? SWORD_REST : REST;
    swordGroup.visible = toSword;
    floor.visible = !toSword;
    falseEdge.visible = false;
    if (toSword) for (const mesh of men) mesh.visible = false;
  };

  const showSword = (zone: SwordZone) => {
    setMode(true);
    figures = [];
    paint(rig, sword, COLORS[0], zone);
    falseEdge.visible = zone === 'falseEdge';
    box = new THREE.Box3(
      new THREE.Vector3(-0.25, -0.14, -0.03),
      new THREE.Vector3(1.1, 0.14, 0.03)
    );
    animate(0, homeward());
  };

  const showPose = (next: Figure[]) => {
    const before = figures;
    const canMorph = !showsSword && before.length === next.length;
    setMode(false);
    const home = homeward();
    const toBox = boundsOf(next);
    const fromBox = canMorph ? box.clone() : toBox;
    animate(canMorph ? POSE_MS : 0, (t) => {
      place(next.map((figure, i) => (canMorph ? mixFigures(rig, before[i], figure, t) : figure)));
      box.min.lerpVectors(fromBox.min, toBox.min, t);
      box.max.lerpVectors(fromBox.max, toBox.max, t);
      home(t);
    });
  };

  const onMove = () => {
    setMoved(true);
    redraw();
  };

  const observer = new ResizeObserver(redraw);
  observer.observe(canvas);
  const onRestored = () => {
    renderer.shadowMap.needsUpdate = true;
    redraw();
  };
  canvas.addEventListener('webglcontextrestored', onRestored);

  return {
    show(next) {
      setMoved(false);
      if ('sword' in next) showSword(next.sword);
      else showPose(decodePose(next.pose));
    },
    turn(dx, dy) {
      if (animation) return;
      view.yaw -= dx * 0.011;
      view.pitch = clamp(view.pitch + dy * 0.008, MIN_PITCH, MAX_PITCH);
      onMove();
    },
    slide(dx, dy) {
      if (animation) return;
      const perPixel =
        (2 * HALF_TAN * camera.position.distanceTo(view.at)) / Math.max(1, canvas.clientHeight);
      const right = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0);
      const up = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 1);
      view.at.addScaledVector(right, -dx * perPixel).addScaledVector(up, dy * perPixel);
      box.clampPoint(view.at, view.at);
      onMove();
    },
    zoom(factor) {
      if (animation) return;
      view.zoom = clamp(view.zoom * factor, 1, MAX_ZOOM);
      onMove();
    },
    reset() {
      const home = homeward();
      animate(RESET_MS, home);
      setMoved(false);
    },
    dispose() {
      cancelAnimationFrame(frame);
      frame = -1;
      observer.disconnect();
      canvas.removeEventListener('webglcontextrestored', onRestored);
      scene.traverse((o) => {
        if (o instanceof THREE.Mesh) o.geometry.dispose();
      });
      material.dispose();
      renderer.dispose();
    },
  };
}
