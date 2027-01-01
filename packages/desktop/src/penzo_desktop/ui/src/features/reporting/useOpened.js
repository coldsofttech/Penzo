import { useState } from 'react';

const NONE = new Set();

export const openedKey = (row) => `${row.currency} ${row.category_id}`;

/** Which rows are open. All close again when `shown`, what is being reported, changes. */
export function useOpened(shown, rows, keyOf = openedKey) {
  const [state, setState] = useState({ shown, keys: NONE });
  const opened = state.shown === shown ? state.keys : NONE;
  const allOpen = rows.every((row) => opened.has(keyOf(row)));
  const toggle = (row) => {
    const keys = new Set(opened);
    if (!keys.delete(keyOf(row))) keys.add(keyOf(row));
    setState({ shown, keys });
  };
  const toggleAll = () => setState({ shown, keys: new Set(allOpen ? [] : rows.map(keyOf)) });
  return { opened, allOpen, toggle, toggleAll };
}
