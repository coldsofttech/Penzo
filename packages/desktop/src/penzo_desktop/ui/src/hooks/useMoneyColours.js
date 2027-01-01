import { useEffect } from 'react';
import { getMoneyColours, setMoneyColours } from '../api/core/index.js';
import { DEFAULT_COLOURS, KINDS, SWATCHES } from '../shared/moneyColours.js';
import { usePreference } from './usePreference.js';

const NAMES = new Set(SWATCHES.map(([name]) => name));
const CHOICES = [DEFAULT_COLOURS];
const usable = (saved) => KINDS.every(([kind]) => NAMES.has(saved?.[kind]));

/** The profile's money colours, applied to the whole page, and a function that changes them. */
export function useMoneyColours(profile) {
  const [colours, choose] = usePreference(
    getMoneyColours,
    setMoneyColours,
    CHOICES,
    profile,
    usable,
  );

  useEffect(() => {
    for (const [kind] of KINDS) {
      document.documentElement.style.setProperty(
        `--money-${kind}`,
        `var(--swatch-${Reflect.get(colours, kind)})`,
      );
    }
  }, [colours]);

  return [colours, choose];
}
