import FilterMenu from '../../shared/components/FilterMenu/FilterMenu.jsx';
import { STATUS_LABELS, TYPE_LABELS } from './details.js';
import { NO_FILTERS } from './filters.js';
import { shortcutProps } from '../../shared/shortcuts/shortcuts.js';

const choices = (all, labels) => [
  { value: '', label: all },
  ...labels.map((label) => ({ value: label, label })),
];

const GROUPS = [
  ['type', 'Type', choices('All types', TYPE_LABELS)],
  ['status', 'Status', choices('All statuses', STATUS_LABELS)],
];

/** A search box and a filter menu that narrow the list of profiles. */
export default function ProfileFilters({ filters, onChange }) {
  const set = (name, value) => onChange({ ...filters, [name]: value });
  return (
    <div className="account-filters" role="search" aria-label="Filter profiles">
      <input
        type="search"
        {...shortcutProps('search')}
        aria-label="Search profiles"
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
