import { useCallback, useEffect, useState } from 'react';
import { getTheme, setTheme as saveTheme } from '../api/core/index.js';

/**
 * The light or dark theme, applied to the document and remembered by Python.
 *
 * @returns {[string, () => void]} The theme and a function that switches it.
 */
export function useTheme() {
  const [theme, setTheme] = useState('light');

  useEffect(() => {
    getTheme()
      .then(setTheme)
      .catch(() => {});
  }, []);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  const toggle = useCallback(() => {
    const next = theme === 'light' ? 'dark' : 'light';
    setTheme(next);
    // Not being able to save only means the choice lasts for this run.
    saveTheme(next).catch(() => {});
  }, [theme]);

  return [theme, toggle];
}
