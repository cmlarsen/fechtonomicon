import type { FigureScene } from './types';

export interface FigureCanvasProps {
  /** Undefined while the pose is loading: whatever is on screen stays. */
  scene: FigureScene | undefined;
  /** Raise it to send the camera back to its starting angle. */
  resetCount: number;
  label: string;
  onMoved: (moved: boolean) => void;
  onFail: () => void;
}
