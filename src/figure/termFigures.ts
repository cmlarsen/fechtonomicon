import type { PoseId } from './data';
import type { SwordZone } from './types';

export type FigureView =
  | { pose: PoseId; label?: string; source?: string; sword?: undefined }
  | { sword: SwordZone; pose?: undefined; label?: undefined; source?: undefined };

/**
 * Which 3D figure illustrates which card. A card that is not listed shows no figure.
 *
 * Left out on purpose, because the card text and the posed picture disagree:
 * - italian.long.posta_dente_di_cinghiaro: the card leads with the left foot, Getty 24r with the right.
 * - italian.long.posta_sagittaria: the card describes Vadi's guard, the pose is Fiore's (Getty 33r).
 */
export const TERM_FIGURES: Record<string, FigureView[]> = {
  'meyer1570.long.vom_tag': [{ pose: 'Tag' }],
  'meyer1570.long.alber': [{ pose: 'Alber' }],
  'meyer1570.long.ochs': [{ pose: 'Ochs' }],
  'meyer1570.long.pflug': [{ pose: 'Pflug' }],
  'meyer1570.long.langort': [{ pose: 'Langort' }],
  'meyer1570.long.hengetort': [{ pose: 'Hangetort', source: 'Meyer 1570, plate F' }],
  'meyer1570.long.schluessel': [{ pose: 'Schluessel', source: 'Meyer 1570, plate D' }],
  'meyer1570.long.einhorn': [{ pose: 'Einhorn', source: 'Meyer 1570, plate E' }],
  'meyer1570.long.nebenhut': [{ pose: 'Nebenhut' }],
  'meyer1570.long.schrankhut': [{ pose: 'Schrankhut', source: 'Meyer 1570, plate F' }],
  'meyer1570.long.zornhut': [{ pose: 'Zornhut' }],
  'meyer1570.long.wechselhut': [{ pose: 'Wechsel' }],
  'meyer1570.long.zwerchhau': [
    { pose: 'MA_Zwerch', label: 'Under the blade', source: 'Meyer 1570, plate L' },
    { pose: 'MA_ZwerchCaught', label: 'Caught', source: 'Meyer 1570, plate N' },
    {
      pose: 'MA_ZwerchCircle',
      label: 'From the circle',
      source: 'Meyer, Lund MS A.4º.2, fol. 14r',
    },
  ],
  'meyer1570.long.schielhau': [{ pose: 'MA_Schielhauw', source: 'Meyer 1570, plate G' }],
  'meyer1570.long.prellhau': [
    { pose: 'MA_PrellhauwSingle', label: 'Single', source: 'Meyer 1570, plate K' },
    { pose: 'MA_PrellhauwDouble', label: 'Double', source: 'Meyer 1570, plate I' },
  ],
  'italian.long.posta_di_donna': [
    { pose: 'F_DonnaDestra', source: 'Fiore, Getty MS Ludwig XV 13, fol. 23v' },
  ],
  'italian.long.posta_di_donna_la_soprana': [
    { pose: 'F_Donna22v', source: 'Fiore, Getty MS Ludwig XV 13, fol. 22v' },
  ],
  'italian.long.posta_di_donna_la_sinestra': [
    { pose: 'F_DonnaSinistra', source: 'Fiore, Getty MS Ludwig XV 13, fol. 23v' },
  ],
  'italian.long.posta_di_fenestra': [
    { pose: 'F_Finestra', source: 'Fiore, Getty MS Ludwig XV 13, fol. 23v' },
  ],
  'italian.long.posta_breve': [
    { pose: 'F_Breve', source: 'Fiore, Getty MS Ludwig XV 13, fol. 24r' },
  ],
  'italian.long.posta_longa': [
    { pose: 'F_Longa', source: 'Fiore, Getty MS Ludwig XV 13, fol. 24r' },
  ],
  'italian.long.posta_frontale_posta_di_corona': [
    { pose: 'F_Frontale', source: 'Fiore, Getty MS Ludwig XV 13, fol. 24v' },
  ],
  'italian.long.mezza_porta_di_ferro': [
    { pose: 'F_PortaMezana', source: 'Fiore, Getty MS Ludwig XV 13, fol. 24r' },
  ],
  'italian.long.tutta_porta_di_ferro_porta_di_ferro_piana_terrena': [
    { pose: 'F_PortaDiFerro', source: 'Fiore, Getty MS Ludwig XV 13, fol. 23v' },
  ],
  'italian.long.posta_di_coda_longa': [
    { pose: 'F_CodaLonga', source: 'Fiore, Getty MS Ludwig XV 13, fol. 24v' },
  ],
  'italian.long.posta_dente_di_cinghiaro_mezana': [
    { pose: 'F_DenteMezano', source: 'Fiore, Getty MS Ludwig XV 13, fol. 24v' },
  ],
  'italian.long.posta_di_bicorno': [
    { pose: 'F_Bicorno', source: 'Fiore, Getty MS Ludwig XV 13, fol. 24v' },
  ],
  'italian.long.colpo_di_villano': [
    {
      pose: 'FP_VillanoCover',
      label: 'The cover',
      source: 'Fiore, Getty MS Ludwig XV 13, fol. 26r',
    },
    {
      pose: 'FP_VillanoThrust',
      label: 'The thrust',
      source: 'Fiore, Getty MS Ludwig XV 13, fol. 26r',
    },
  ],
  'italian.long.mezza_spada': [
    { pose: 'FP_CrossMid', source: 'Fiore, Getty MS Ludwig XV 13, fol. 25v' },
  ],
  'italian.long.zogho_largo': [
    {
      pose: 'FP_CrossPoint',
      label: 'At the points',
      source: 'Fiore, Getty MS Ludwig XV 13, fol. 25r',
    },
    {
      pose: 'FP_CrossMid',
      label: 'At mid-sword',
      source: 'Fiore, Getty MS Ludwig XV 13, fol. 25v',
    },
    {
      pose: 'FP_FaceThrust',
      label: 'Thrust to the face',
      source: 'Fiore, Getty MS Ludwig XV 13, fol. 25r',
    },
  ],
  'meyer1570.long.ort': [{ sword: 'point' }],
  'meyer1570.long.schwaeche': [{ sword: 'weak' }],
  'meyer1570.long.staerke': [{ sword: 'strong' }],
  'meyer1570.long.lange_schneide': [{ sword: 'trueEdge' }],
  'meyer1570.long.kurze_schneide': [{ sword: 'falseEdge' }],
  'meyer1570.long.kreuz': [{ sword: 'cross' }],
  'meyer1570.long.knopf': [{ sword: 'pommel' }],
};

export const getTermFigures = (termId: string): FigureView[] | undefined => TERM_FIGURES[termId];
