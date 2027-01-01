/** Whether the plan has no room for another merchant of the family's own. */
export function isMerchantsFull({ merchants, merchantPlan }) {
  const limit = merchantPlan.custom_limit;
  return limit !== null && merchants.filter((each) => !each.system).length >= limit;
}

/** Whether the plan has no room for another category, or subcategory of `parent`. */
export function isFull({ categories, plan }, parent) {
  const limit = parent ? plan.subcategory_limit : plan.custom_limit;
  if (limit === null) return false;
  const counted = parent
    ? categories.filter((each) => each.parent_id === parent.id)
    : categories.filter((each) => each.custom && each.parent_id === null);
  return counted.length >= limit;
}
