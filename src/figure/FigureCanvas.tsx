import { useEffect, useRef } from 'react';
import { loadRig } from './data';
import type { FigureCanvasProps } from './FigureCanvas.types';
import type { FigureViewer } from './viewer';

const KEYS: Record<string, (v: FigureViewer) => void> = {
  ArrowLeft: (v) => v.turn(-20, 0),
  ArrowRight: (v) => v.turn(20, 0),
  ArrowUp: (v) => v.turn(0, -20),
  ArrowDown: (v) => v.turn(0, 20),
  '+': (v) => v.zoom(1.2),
  '=': (v) => v.zoom(1.2),
  '-': (v) => v.zoom(1 / 1.2),
};

/**
 * Drag turns, two fingers or shift-drag slide, pinch or ctrl-scroll zooms.
 * A plain scroll, or a finger moving up or down, is left to the page.
 */
function listen(canvas: HTMLCanvasElement, viewer: FigureViewer) {
  const fingers = new Map<number, { x: number; y: number }>();
  const down = (e: PointerEvent) => {
    fingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    canvas.setPointerCapture(e.pointerId);
  };
  const up = (e: PointerEvent) => fingers.delete(e.pointerId);
  const move = (e: PointerEvent) => {
    const last = fingers.get(e.pointerId);
    if (!last) return;
    const dx = e.clientX - last.x;
    const dy = e.clientY - last.y;
    const other = [...fingers].find(([id]) => id !== e.pointerId)?.[1];
    fingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (other) {
      const before = Math.hypot(last.x - other.x, last.y - other.y);
      const after = Math.hypot(e.clientX - other.x, e.clientY - other.y);
      if (before > 0) viewer.zoom(after / before);
      viewer.slide(dx / 2, dy / 2);
    } else if (e.shiftKey || e.buttons & 2) {
      viewer.slide(dx, dy);
    } else {
      viewer.turn(dx, dy);
    }
  };
  const wheel = (e: WheelEvent) => {
    if (!e.ctrlKey && !e.metaKey) return; // a trackpad pinch arrives as ctrl + wheel
    e.preventDefault();
    viewer.zoom(Math.exp(-e.deltaY * 0.01));
  };
  const key = (e: KeyboardEvent) => {
    const act = !e.ctrlKey && !e.metaKey && !e.altKey && KEYS[e.key];
    if (!act) return;
    e.preventDefault();
    act(viewer);
  };
  const menu = (e: Event) => e.preventDefault();
  canvas.addEventListener('pointerdown', down);
  canvas.addEventListener('pointermove', move);
  canvas.addEventListener('pointerup', up);
  canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('wheel', wheel, { passive: false });
  canvas.addEventListener('keydown', key);
  canvas.addEventListener('contextmenu', menu);
}

/** Web: the viewer draws straight into a canvas. See FigureCanvas.native.tsx for iOS and Android. */
export function FigureCanvas({ scene, resetCount, label, onMoved, onFail }: FigureCanvasProps) {
  const host = useRef<HTMLDivElement>(null);
  const viewer = useRef<FigureViewer | null>(null);
  const latest = useRef({ scene, onMoved, onFail });
  latest.current = { scene, onMoved, onFail };

  useEffect(() => {
    let gone = false;
    // A canvas cannot get a second WebGL context after the first is released, so each mount makes its own.
    const canvas = document.createElement('canvas');
    canvas.style.cssText =
      'display:block;width:100%;height:100%;touch-action:pan-y;cursor:grab;user-select:none';
    canvas.tabIndex = 0;
    canvas.setAttribute('role', 'img');
    host.current?.append(canvas);
    Promise.all([import('./viewer'), loadRig()])
      .then(([{ createFigureViewer }, rig]) => {
        if (gone) return;
        viewer.current = createFigureViewer({
          canvas,
          rig,
          onMoved: (moved) => latest.current.onMoved(moved),
        });
        listen(canvas, viewer.current);
        if (latest.current.scene) viewer.current.show(latest.current.scene);
      })
      .catch(() => {
        if (!gone) latest.current.onFail();
      });
    return () => {
      gone = true;
      viewer.current?.dispose();
      viewer.current = null;
      canvas.remove();
    };
  }, []);

  useEffect(() => {
    if (scene) viewer.current?.show(scene);
  }, [scene]);

  useEffect(() => {
    if (resetCount) viewer.current?.reset();
  }, [resetCount]);

  useEffect(() => {
    host.current
      ?.querySelector('canvas')
      ?.setAttribute('aria-label', `${label}. Arrow keys turn it, plus and minus zoom.`);
  }, [label]);

  return <div ref={host} style={{ width: '100%', height: '100%' }} />;
}
