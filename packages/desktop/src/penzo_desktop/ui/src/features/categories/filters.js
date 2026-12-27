import { CATEGORY_TYPES } from './options.js';

export const NO_FILTERS = { search: '', type: '', source: '' };

export const SOURCES = [
  { value: 'system', label: 'Built-in' },
  { value: 'shared', label: 'Shared' },
  { value: 'private', label: 'Only you' },
];

export const sourceOf = (category) => {
  if (category.system) return 'system';
  return category.shared ? 'shared' : 'private';
};

const labelOf = (choices, value) => choices.find((each) => each.value === value)?.label ?? '';

/** What a category shows in each column. */
export const valuesOf = (category) => ({
  name: category.name,
  type: labelOf(CATEGORY_TYPES, category.type),
  source: labelOf(SOURCES, sourceOf(category)),
  count: category.children ? String(category.children.length) : '',
});

/**
 * The grouped categories that pass every filter. A category that passes keeps all its
 * subcategories; otherwise it stays for those that pass. `matched` says that a search found
 * a subcategory, so the group should be open.
 */
export function filterCategories(groups, { search, type, source }) {
  const wanted = search.trim().toLocaleLowerCase();
  const passes = (each) =>
    (!type || each.type === type) &&
    (!source || sourceOf(each) === source) &&
    (!wanted || each.name.toLocaleLowerCase().includes(wanted));
  return groups.flatMap((top) => {
    const found = top.children.filter(passes);
    const whole = passes(top);
    if (!whole && !found.length) return [];
    return [
      {
        ...top,
        shown: whole ? top.children : found,
        matched: Boolean(wanted) && found.length > 0,
      },
    ];
  });
}
