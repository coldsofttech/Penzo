import { useSyncExternalStore } from 'react';

const current = () => document.documentElement.dataset.theme || 'light';

const subscribe = (onChange) => {
  const observer = new MutationObserver(onChange);
  observer.observe(document.documentElement, { attributeFilter: ['data-theme'] });
  return () => observer.disconnect();
};

/** The theme on the document, so images match the page around them. */
export function useDocumentTheme() {
  return useSyncExternalStore(subscribe, current);
}
