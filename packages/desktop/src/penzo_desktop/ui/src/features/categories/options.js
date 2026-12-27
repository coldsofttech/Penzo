export const CATEGORY_TYPES = [
  { value: 'spend', label: 'Spend' },
  { value: 'income', label: 'Income' },
  { value: 'neutral', label: 'Neutral (not counted as spend)' },
  { value: 'excluded', label: 'Excluded from totals' },
];

/** The top categories, each with its subcategories, in the order they arrived. */
export function grouped(categories) {
  return categories
    .filter((each) => !each.parent_id)
    .map((top) => ({ ...top, children: categories.filter((each) => each.parent_id === top.id) }));
}

/** Every category as a choice, a subcategory written as "Parent - Child". */
export function categoryOptions(categories) {
  return grouped(categories).flatMap((top) => [
    { value: top.id, label: top.name },
    ...top.children.map((each) => ({ value: each.id, label: `${top.name} - ${each.name}` })),
  ]);
}

export function categoryName(categories, id) {
  return categoryOptions(categories).find((each) => each.value === id)?.label ?? 'None';
}

/** The admin may change anything; others only what they added and nobody shares yet. */
export const canChange = (item, admin) => admin || !item.shared;
