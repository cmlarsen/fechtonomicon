import type { FigureScene, RigData } from './types';
import { createFigureViewer, type FigureViewer } from './viewer';

/**
 * Runs inside the WebView on iOS and Android. `yarn build:figure` bundles it into assets/figure/viewer.json.
 * The app calls window.figure, and this page answers with short string messages.
 */
declare global {
  interface Window {
    ReactNativeWebView?: { postMessage(message: string): void };
    figure?: FigureViewer & { load(rig: RigData): void };
  }
}

const post = (message: 'ready' | 'moved' | 'home' | 'failed') =>
  window.ReactNativeWebView?.postMessage(message);

let viewer: FigureViewer | undefined;
const canvas = document.querySelector('canvas') as HTMLCanvasElement;

window.figure = {
  load(rig) {
    try {
      viewer = createFigureViewer({
        canvas,
        rig,
        onMoved: (moved) => post(moved ? 'moved' : 'home'),
      });
    } catch {
      post('failed');
    }
  },
  show: (scene: FigureScene) => viewer?.show(scene),
  turn: (dx, dy) => viewer?.turn(dx, dy),
  slide: (dx, dy) => viewer?.slide(dx, dy),
  zoom: (factor) => viewer?.zoom(factor),
  reset: () => viewer?.reset(),
  dispose: () => viewer?.dispose(),
};
post('ready');
