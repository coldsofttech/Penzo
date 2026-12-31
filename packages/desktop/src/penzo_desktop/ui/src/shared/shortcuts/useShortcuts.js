import { useEffect } from 'react';
import { shortcutFor } from './shortcuts.js';

/** The dialog on top, which keys act within while it is open. */
const openDialog = () => [...document.querySelectorAll('dialog[open]')].pop();

/** Clicks, or for search moves to, the control on screen marked for this shortcut. */
function runControl(id) {
  const scope = openDialog() ?? document;
  const marked = [...scope.querySelectorAll(`[data-shortcut="${id}"]`)];
  // A closed card's contents are not on screen either.
  const unseen = '[hidden], details:not([open]) > :not(summary)';
  const control = marked.find((element) => !element.closest(unseen));
  if (!control) return false;
  if (id === 'search') control.focus();
  else control.click();
  return true;
}

/**
 * The app-wide keyboard shortcuts.
 * `actions` are the app's own, by shortcut id; `onPage` opens a page.
 */
export function useShortcuts({ actions, onPage, admin, junior }) {
  useEffect(() => {
    if (!actions) return undefined;
    const onKeyDown = (event) => {
      const found = shortcutFor(event);
      if (!found || event.repeat) return;
      if (found.control) {
        // Left to the browser when the page has nothing for it.
        if (runControl(found.id)) event.preventDefault();
        return;
      }
      event.preventDefault();
      // Leaving a dialog by a key would lose what was typed into it.
      const leaves = found.view || ['back', 'forward', 'signout'].includes(found.id);
      if (leaves && openDialog()) return;
      if (!found.view) actions[found.id]?.();
      else if ((admin || !found.admin) && !(junior && found.adult)) onPage(found.view);
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  });
}
