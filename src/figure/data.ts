import type { PoseData, RigData } from './types';

// Loaded on demand. On web each file is its own download.
// scripts/figure/build_data.py reads this list to know which poses to write.
const loaders = {
  Alber: () => import('../../assets/figure/poses/Alber.json'),
  Einhorn: () => import('../../assets/figure/poses/Einhorn.json'),
  FP_CrossMid: () => import('../../assets/figure/poses/FP_CrossMid.json'),
  FP_CrossPoint: () => import('../../assets/figure/poses/FP_CrossPoint.json'),
  FP_FaceThrust: () => import('../../assets/figure/poses/FP_FaceThrust.json'),
  FP_VillanoCover: () => import('../../assets/figure/poses/FP_VillanoCover.json'),
  FP_VillanoThrust: () => import('../../assets/figure/poses/FP_VillanoThrust.json'),
  F_Bicorno: () => import('../../assets/figure/poses/F_Bicorno.json'),
  F_Breve: () => import('../../assets/figure/poses/F_Breve.json'),
  F_CodaLonga: () => import('../../assets/figure/poses/F_CodaLonga.json'),
  F_DenteMezano: () => import('../../assets/figure/poses/F_DenteMezano.json'),
  F_Donna22v: () => import('../../assets/figure/poses/F_Donna22v.json'),
  F_DonnaDestra: () => import('../../assets/figure/poses/F_DonnaDestra.json'),
  F_DonnaSinistra: () => import('../../assets/figure/poses/F_DonnaSinistra.json'),
  F_Finestra: () => import('../../assets/figure/poses/F_Finestra.json'),
  F_Frontale: () => import('../../assets/figure/poses/F_Frontale.json'),
  F_Longa: () => import('../../assets/figure/poses/F_Longa.json'),
  F_PortaDiFerro: () => import('../../assets/figure/poses/F_PortaDiFerro.json'),
  F_PortaMezana: () => import('../../assets/figure/poses/F_PortaMezana.json'),
  Hangetort: () => import('../../assets/figure/poses/Hangetort.json'),
  Langort: () => import('../../assets/figure/poses/Langort.json'),
  MA_PrellhauwDouble: () => import('../../assets/figure/poses/MA_PrellhauwDouble.json'),
  MA_PrellhauwSingle: () => import('../../assets/figure/poses/MA_PrellhauwSingle.json'),
  MA_Schielhauw: () => import('../../assets/figure/poses/MA_Schielhauw.json'),
  MA_Zwerch: () => import('../../assets/figure/poses/MA_Zwerch.json'),
  MA_ZwerchCaught: () => import('../../assets/figure/poses/MA_ZwerchCaught.json'),
  MA_ZwerchCircle: () => import('../../assets/figure/poses/MA_ZwerchCircle.json'),
  Nebenhut: () => import('../../assets/figure/poses/Nebenhut.json'),
  Ochs: () => import('../../assets/figure/poses/Ochs.json'),
  Pflug: () => import('../../assets/figure/poses/Pflug.json'),
  Schluessel: () => import('../../assets/figure/poses/Schluessel.json'),
  Schrankhut: () => import('../../assets/figure/poses/Schrankhut.json'),
  Tag: () => import('../../assets/figure/poses/Tag.json'),
  Wechsel: () => import('../../assets/figure/poses/Wechsel.json'),
  Zornhut: () => import('../../assets/figure/poses/Zornhut.json'),
};

export type PoseId = keyof typeof loaders;

const unwrap = <T>(module: unknown): T => ((module as { default?: T }).default ?? module) as T;

export const loadRig = (): Promise<RigData> =>
  import('../../assets/figure/rig.json').then((m) => unwrap<RigData>(m));

export const loadPose = (id: PoseId): Promise<PoseData> =>
  loaders[id]().then((m) => unwrap<PoseData>(m));
