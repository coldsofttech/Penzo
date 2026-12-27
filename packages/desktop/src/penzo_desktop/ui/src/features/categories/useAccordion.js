import { useState } from 'react';

/**
 * Which categories are open. All start closed, except those a search found something inside.
 * What the profile opens or closes is forgotten when the search changes.
 */
export function useAccordion(search) {
  const [state, setState] = useState({ search, open: new Map() });
  const chosen = state.search === search ? state.open : new Map();
  const isOpen = (category) => chosen.get(category.id) ?? category.matched;
  const set = (categories, open) =>
    setState({
      search,
      open: new Map([...chosen, ...categories.map((each) => [each.id, open])]),
    });
  return { isOpen, set, toggle: (category) => set([category], !isOpen(category)) };
}
