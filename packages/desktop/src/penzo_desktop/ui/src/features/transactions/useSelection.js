import { useState } from 'react';

const NONE = new Set();

/** The ticked rows of the page `key` names; another page starts with none. */
export function useSelection(key) {
  const [state, setState] = useState({ key, ids: NONE });
  const ids = state.key === key ? state.ids : NONE;
  const set = (next) => setState({ key, ids: new Set(next) });
  const toggle = (id) => {
    const next = new Set(ids);
    if (!next.delete(id)) next.add(id);
    set(next);
  };
  return { ids, set, toggle };
}
