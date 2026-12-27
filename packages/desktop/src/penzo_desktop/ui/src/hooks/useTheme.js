import { useCallback, useEffect } from 'react';
import { getTheme, setTheme } from '../api/core/index.js';
import { usePreference } from './usePreference.js';

const CHOICES = ['light', 'dark'];

/**
 * The light or dark theme, applied to the document.
 *
 * @param {string | null} profile
 * @returns {[string, () => void]} The theme and a function that switches it.
 */
export function useTheme(profile) {
  const [theme, choose] = usePreference(getTheme, setTheme, CHOICES, profile);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  const toggle = useCallback(() => choose(theme === 'light' ? 'dark' : 'light'), [choose, theme]);
  return [theme, toggle];
}
