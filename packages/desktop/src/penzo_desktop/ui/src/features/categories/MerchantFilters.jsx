import FilterMenu from '../../shared/components/FilterMenu/FilterMenu.jsx';
import { REGIONS, SOURCES } from './filters.js';
import { NO_MERCHANT_FILTERS } from './merchantList.js';
import { categoryOptions, typeOptions } from './options.js';
import { shortcutProps } from '../../shared/shortcuts/shortcuts.js';

const all = (label, choices) => [{ value: '', label }, ...choices];

/** A search box and a filter menu that narrow the list of merchants. */
export default function MerchantFilters({ categories, types, filters, onChange }) {
  const set = (name, value) => onChange({ ...filters, [name]: value });
  const groups = [
    ['category', 'Category', all('All categories', categoryOptions(categories))],
    [
      'type',
      'Type',
      all('All types', typeOptions(types.map((each) => ({ ...each, available: true })))),
    ],
    ['region', 'Region', all('All regions', REGIONS)],
    ['source', 'Source', all('All sources', SOURCES)],
  ];
  return (
    <div className="account-filters" role="search" aria-label="Filter merchants">
      <input
        type="search"
        {...shortcutProps('search')}
        aria-label="Search merchants"
        placeholder="Search name"
        value={filters.search}
        onChange={(event) => set('search', event.target.value)}
      />
      <FilterMenu
        groups={groups}
        filters={filters}
        onChange={set}
        // The search box keeps what was typed.
        onClear={() => onChange({ ...NO_MERCHANT_FILTERS, search: filters.search })}
      />
    </div>
  );
}
