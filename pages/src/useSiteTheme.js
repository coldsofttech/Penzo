import { useCallback, useEffect, useState } from 'react';

const KEY = 'penzo-site-theme';

const stored = () => {
  try {
    return localStorage.getItem(KEY);
  } catch {
    return null;
  }
};

const system = () => window.matchMedia?.('(prefers-color-scheme: dark)');

/** The device's light or dark theme until the visitor picks one, applied to the document. */
export function useSiteTheme() {
  const [choice, setChoice] = useState(stored);
  const [dark, setDark] = useState(() => Boolean(system()?.matches));

  useEffect(() => {
    const query = system();
    if (!query) return undefined;
    const follow = (event) => setDark(event.matches);
    query.addEventListener('change', follow);
    return () => query.removeEventListener('change', follow);
  }, []);

  const theme = ['light', 'dark'].includes(choice) ? choice : dark ? 'dark' : 'light';

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  const toggle = useCallback(() => {
    const next = theme === 'dark' ? 'light' : 'dark';
    setChoice(next);
    try {
      localStorage.setItem(KEY, next);
    } catch {
      // Storage can be blocked; the choice then lasts for this visit.
    }
  }, [theme]);

  return [theme, toggle];
}
