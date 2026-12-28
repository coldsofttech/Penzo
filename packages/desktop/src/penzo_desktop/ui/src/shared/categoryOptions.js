/** The top categories, each with its subcategories, in the order they arrived. */
export function grouped(categories) {
  return categories
    .filter((each) => !each.parent_id)
    .map((top) => ({ ...top, children: categories.filter((each) => each.parent_id === top.id) }));
}

/** Every category as a choice, a subcategory written as "Parent - Child". */
export function categoryOptions(categories) {
  return grouped(categories).flatMap((top) => [
    { value: top.id, label: top.name, icon: top.icon ?? 'tag' },
    ...top.children.map((each) => ({
      value: each.id,
      label: `${top.name} - ${each.name}`,
      icon: each.icon ?? 'tag',
    })),
  ]);
}
