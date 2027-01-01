import { categoryOptions } from './options.js';

/** What a pending category or merchant can be merged into: shared ones of the same level. */
export function mergeChoices(item, { categories, merchants }) {
  if (item.kind === 'merchant') {
    return merchants
      .filter((each) => each.shared)
      .map((each) => ({ value: each.id, label: each.name }));
  }
  // The admin's own list does not hold another profile's pending category.
  const shared = categories.filter((each) => each.shared);
  return categoryOptions(shared);
}
