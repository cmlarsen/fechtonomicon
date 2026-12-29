export type Discipline =
  | 'italian-longsword'
  | 'german-longsword'
  | 'vadi-longsword'
  | 'capoferro-rapier'
  | 'messer';

export interface DisciplineInfo {
  name: string;
  shortName: string;
  color: string;
}

export const DISCIPLINE_INFO: Record<Discipline, DisciplineInfo> = {
  'italian-longsword': {
    name: 'Italian Longsword',
    shortName: 'Italian LS',
    color: '#8B2C2C',
  },
  'german-longsword': {
    name: 'German Longsword',
    shortName: 'German LS',
    color: '#5C3D2E',
  },
  'vadi-longsword': {
    name: 'Vadi Longsword',
    shortName: 'Vadi LS',
    color: '#6B4423',
  },
  'capoferro-rapier': {
    name: 'Capo Ferro Rapier',
    shortName: 'Capo Ferro',
    color: '#34556B',
  },
  messer: {
    name: 'Messer',
    shortName: 'Messer',
    color: '#2D4A2D',
  },
};

export interface Citation {
  type: string;
  ref: string;
  locator?: string;
  note?: string;
}

export interface SourcePrimary {
  work: string;
  section: string;
  folio_or_marker: string;
}

export interface VideoLink {
  title: string;
  url: string;
}

export type SourceType = 'text' | 'plate' | 'manuscript' | 'article' | 'video';

/** An external reference shown as a tappable link on the card */
export interface SourceLink {
  title: string;
  url: string;
  type: SourceType;
  author?: string;
  note?: string;
}

export interface OriginalText {
  text: string;
  translation: string;
  place: string;
  textCredit?: string;
  translationCredit: string;
  url: string;
}

/** The text of a card that can differ from one source or master to another */
export interface TermText {
  briefDescription: string;
  fullDescription?: string;
  briefApplication?: string;
  fullApplication?: string;
  original?: OriginalText;
}

/** An alternative reading of a term, shown as its own tab on the card */
export interface Interpretation extends TermText {
  /** Unique within the card; edit suggestions use it to find this reading */
  id: string;
  /** Short tab label, e.g. "Liechtenauer" */
  label: string;
  /** The text or teacher this reading comes from */
  attribution: string;
  /** Set when this source uses a different name for the term */
  originalTerm?: string;
  englishTerm?: string;
  sources?: SourceLink[];
}

export interface Term extends TermText {
  id: string;
  category: string;
  weapon: string;
  originalTerm: string;
  englishTerm: string;
  /** Tab label and source of the card's own text; required with `interpretations` */
  interpretationLabel?: string;
  attribution?: string;
  interpretations?: Interpretation[];
  related?: string[];
  source_primary?: SourcePrimary;
  citations?: Citation[];
  status?: string;
  videoLinks?: VideoLink[];
  sources?: SourceLink[];
  // Computed property for backwards compatibility
  discipline?: Discipline;
}

export interface AppState {
  currentCard: Term | null;
  viewedCardIds: string[];
  selectedDisciplines: Discipline[];
  allCards: Term[];
}

export interface StorageKeys {
  VIEWED_CARDS: 'viewedCards';
  SELECTED_DISCIPLINES: 'selectedDisciplines';
  LAST_CARD_SHOWN: 'lastCardShown';
  USER_ID: 'userId';
}

export const STORAGE_KEYS: StorageKeys = {
  VIEWED_CARDS: 'viewedCards',
  SELECTED_DISCIPLINES: 'selectedDisciplines',
  LAST_CARD_SHOWN: 'lastCardShown',
  USER_ID: 'userId',
};
