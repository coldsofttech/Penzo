/** Whether the plan has no room for another category, or subcategory of `parent`. */
export function isFull({ categories, plan }, parent) {
  const limit = parent ? plan.subcategory_limit : plan.custom_limit;
  if (limit === null) return false;
  const counted = parent
    ? categories.filter((each) => each.parent_id === parent.id)
    : categories.filter((each) => each.custom && each.parent_id === null);
  return counted.length >= limit;
}
