import FilterMenu from '../../shared/components/FilterMenu/FilterMenu.jsx';
import { NO_FILTERS } from './filters.js';
import { INSTITUTION_KINDS, SOURCES } from './types.js';
import { shortcutProps } from '../../shared/shortcuts/shortcuts.js';

/** A search box and a filter menu that narrow the list of institutions. */
export default function InstitutionFilters({ filters, countries, onChange }) {
  const set = (name, value) => onChange({ ...filters, [name]: value });
  const groups = [
    ['kind', 'Kind', 'All kinds', INSTITUTION_KINDS],
    ['country', 'Country', 'All countries', countries],
    ['source', 'Source', 'System and user', SOURCES],
  ].map(([name, label, all, options]) => [name, label, [{ value: '', label: all }, ...options]]);
  return (
    <div className="account-filters" role="search" aria-label="Filter banks and companies">
      <input
        type="search"
        {...shortcutProps('search')}
        aria-label="Search banks and companies"
        placeholder="Search name"
        value={filters.search}
        onChange={(event) => set('search', event.target.value)}
      />
      <FilterMenu
        groups={groups}
        filters={filters}
        onChange={set}
        // The search box keeps what was typed.
        onClear={() => onChange({ ...NO_FILTERS, search: filters.search })}
      />
    </div>
  );
}
