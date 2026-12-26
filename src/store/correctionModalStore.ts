import { create } from 'zustand';
import type { Term } from '../types/term';

interface CorrectionModalData {
  card: Term;
  fieldName: string;
  fieldValue: string;
  interpretationId?: string;
}

interface CorrectionModalStore {
  isOpen: boolean;
  data: CorrectionModalData | null;

  openModal: (card: Term, fieldName: string, fieldValue: string, interpretationId?: string) => void;
  closeModal: () => void;
}

export const useCorrectionModalStore = create<CorrectionModalStore>((set) => ({
  isOpen: false,
  data: null,

  openModal: (card, fieldName, fieldValue, interpretationId) => {
    set({
      isOpen: true,
      data: {
        card,
        fieldName,
        fieldValue,
        interpretationId,
      },
    });
  },

  closeModal: () => {
    set({
      isOpen: false,
      data: null,
    });
  },
}));
