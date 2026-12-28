import { REGIONS, SOURCES } from './filters.js';
import { categoryName, merchantTypeIcon, merchantTypeName } from './options.js';

// The table's columns besides Name, which is always shown.
export const COLUMNS = [
  ['category', 'Category'],
  ['type', 'Type'],
  ['region', 'Region'],
  ['source', 'Source'],
  ['keywords', 'Keywords'],
];

/** What the table shows until the profile chooses otherwise. */
export const DEFAULT_COLUMNS = ['category', 'type', 'source'];

export const NO_MERCHANT_FILTERS = { search: '', category: '', type: '', region: '', source: '' };

const sourceOf = (merchant) => (merchant.system ? 'system' : 'user');

/** Each merchant with what it shows in each column. */
export const merchantRows = (merchants, categories, types) =>
  merchants.map((merchant) => ({
    merchant,
    icon: merchantTypeIcon(types, merchant.type),
    values: {
      name: merchant.name,
      category: categoryName(categories, merchant.category_id),
      type: merchantTypeName(types, merchant.type),
      region: REGIONS.find((each) => each.value === merchant.region)?.label ?? '—',
      source: SOURCES.find((each) => each.value === sourceOf(merchant)).label,
      keywords:
        [...(merchant.keywords ?? []), ...(merchant.added_keywords ?? [])].join(', ') || '—',
    },
  }));

/** The rows that pass every filter. */
export function filterMerchants(rows, { search, category, type, region, source }) {
  const wanted = search.trim().toLocaleLowerCase();
  return rows.filter(
    ({ merchant }) =>
      (!category || merchant.category_id === category) &&
      (!type || merchant.type === type) &&
      (!region || merchant.region === region) &&
      (!source || sourceOf(merchant) === source) &&
      (!wanted || merchant.name.toLocaleLowerCase().includes(wanted)),
  );
}
