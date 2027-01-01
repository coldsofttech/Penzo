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

// The shipped Transfers - FX fee. Its id is the same in every family.
const FEE = '45e6f742-a151-5dd2-ab8e-71518e9a0e5c';

/** The categories a person can choose: FX fee is only for a transfer's own fee entry. */
export const assignable = (categories) => categories.filter((each) => each.id !== FEE);
