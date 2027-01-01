import { categoryOptions, grouped } from '../../shared/categoryOptions.js';
import { merchantTypeIcon, NO_TYPE_ICON } from '../../shared/merchantIcons.js';

export { categoryOptions, grouped };

export const CATEGORY_TYPES = [
  { value: 'spend', label: 'Spend' },
  { value: 'income', label: 'Income' },
  { value: 'neutral', label: 'Neutral (not counted as spend)' },
  { value: 'excluded', label: 'Excluded from totals' },
];

/** The types as choices: those the plan allows, and the one already chosen. */
export const typeOptions = (types, chosen) =>
  types
    .filter((each) => each.available || each.key === chosen)
    .map((each) => ({ value: each.key, label: each.name, icon: each.icon }));

export { merchantTypeIcon, NO_TYPE_ICON };

export const merchantTypeName = (types, type) =>
  types.find((each) => each.key === type)?.name ?? 'None';

export function categoryName(categories, id) {
  return categoryOptions(categories).find((each) => each.value === id)?.label ?? 'None';
}

/** The admin may change anything; others only what they added and nobody shares yet. */
export const canChange = (item, admin) => admin || !item.shared;
