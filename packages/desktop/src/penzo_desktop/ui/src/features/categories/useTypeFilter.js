import { useState } from 'react';

const isSubcategory = (entry) => Boolean(entry.subcategory);

/** Narrows the pending list to categories or subcategories, when it has any subcategory. */
export function useTypeFilter(pending, onSwitch) {
  const [picked, setPicked] = useState('all');
  const count = pending.filter(isSubcategory).length;
  const type = count ? picked : 'all';
  const listed =
    type === 'all'
      ? pending
      : pending.filter((each) => isSubcategory(each) === (type === 'subcategory'));
  const tabs = count && [
    ['all', `All (${pending.length})`],
    ['category', `Categories (${pending.length - count})`],
    ['subcategory', `Subcategories (${count})`],
  ];
  const pick = (next) => {
    setPicked(next);
    onSwitch();
  };
  return { type, listed, tabs, pick };
}
