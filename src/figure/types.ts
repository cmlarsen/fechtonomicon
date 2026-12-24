export type SwordZone = 'point' | 'weak' | 'strong' | 'trueEdge' | 'falseEdge' | 'cross' | 'pommel';

/** The shared model. Strings are base64 typed arrays, written by scripts/figure/build_data.py. */
export interface RigData {
  vertexCount: number;
  partCount: number;
  index: string;
  material: string;
  shade: string;
  part: string;
  local: string;
  soft: number[];
  /** [parent, child, joint in the parent's frame (3), joint in the child's frame (3)] */
  tree: number[][];
  zone: string;
  sword: string;
}

/** One pose: a rotation and a position per part, and the vertices of the parts that bend. */
export interface PoseData {
  figures: { q: number[]; t: number[]; soft: string[] }[];
}

/** What the viewer is asked to show. */
export type FigureScene = { pose: PoseData } | { sword: SwordZone };
