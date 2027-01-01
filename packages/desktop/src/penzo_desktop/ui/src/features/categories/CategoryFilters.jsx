import FilterMenu from '../../shared/components/FilterMenu/FilterMenu.jsx';
import { NO_FILTERS, SOURCES } from './filters.js';
import { CATEGORY_TYPES } from './options.js';
import { shortcutProps } from '../../shared/shortcuts/shortcuts.js';

const GROUPS = [
  ['type', 'Type', [{ value: '', label: 'All types' }, ...CATEGORY_TYPES]],
  ['source', 'Source', [{ value: '', label: 'All sources' }, ...SOURCES]],
];

/** A search box and a filter menu that narrow the list of categories. */
export default function CategoryFilters({ filters, onChange }) {
  const set = (name, value) => onChange({ ...filters, [name]: value });
  return (
    <div className="account-filters" role="search" aria-label="Filter categories">
      <input
        type="search"
        {...shortcutProps('search')}
        aria-label="Search categories"
        placeholder="Search name"
        value={filters.search}
        onChange={(event) => set('search', event.target.value)}
      />
      <FilterMenu
        groups={GROUPS}
        filters={filters}
        onChange={set}
        // The search box keeps what was typed.
        onClear={() => onChange({ ...NO_FILTERS, search: filters.search })}
      />
    </div>
  );
}
