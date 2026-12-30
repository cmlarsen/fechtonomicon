import AsyncStorage from '@react-native-async-storage/async-storage';
import { create } from 'zustand';
import { createJSONStorage, persist } from 'zustand/middleware';
import { Discipline, Term } from '../types/term';

const LEGACY_DISCIPLINE_MAP: Record<string, Discipline> = {
  'german-longsword': 'meyer-longsword',
};

function normalizeDisciplines(disciplines: string[] | undefined): Discipline[] {
  if (!disciplines || disciplines.length === 0) {
    return ['italian-longsword'];
  }

  return disciplines
    .map((discipline) => LEGACY_DISCIPLINE_MAP[discipline] ?? discipline)
    .filter(
      (discipline): discipline is Discipline =>
        discipline === 'italian-longsword' ||
        discipline === 'meyer-longsword' ||
        discipline === 'liechtenauer-longsword' ||
        discipline === 'vadi-longsword'
    );
}

interface TermStore {
  selectedDisciplines: Discipline[];
  allCards: Term[];

  loadCards: (cards: Term[]) => void;
  toggleDiscipline: (discipline: Discipline) => void;
  setSelectedDisciplines: (disciplines: Discipline[]) => void;
}

export const useTermStore = create<TermStore>()(
  persist(
    (set) => ({
      selectedDisciplines: ['italian-longsword'],
      allCards: [],

      loadCards: (cards: Term[]) => {
        set({ allCards: cards });
      },

      toggleDiscipline: (discipline: Discipline) => {
        set({ selectedDisciplines: [discipline] });
      },

      setSelectedDisciplines: (disciplines: Discipline[]) => {
        set({ selectedDisciplines: disciplines });
      },
    }),
    {
      name: 'term-storage',
      version: 2,
      storage: createJSONStorage(() => AsyncStorage),
      migrate: (persistedState) => {
        const state = persistedState as TermStore | undefined;
        if (!state) return persistedState;

        return {
          ...state,
          selectedDisciplines: normalizeDisciplines(state.selectedDisciplines as string[]),
        };
      },
      partialize: (state) => ({
        selectedDisciplines: normalizeDisciplines(state.selectedDisciplines),
      }),
    }
  )
);
