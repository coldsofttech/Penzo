import FilterMenu from '../../shared/components/FilterMenu/FilterMenu.jsx';
import { NO_FILTERS } from './filters.js';
import { ACCOUNT_TYPES } from './types.js';

const STATUSES = [
  { value: 'open', label: 'Open' },
  { value: 'closed', label: 'Closed' },
];

/** A search box and a filter menu that narrow the list of accounts. */
export default function AccountFilters({ filters, choices, onChange, children }) {
  const set = (name, value) => onChange({ ...filters, [name]: value });
  const groups = [
    ...(choices.profile_id ? [['profile_id', 'User name', 'All users', choices.profile_id]] : []),
    ['type', 'Type', 'All types', ACCOUNT_TYPES],
    ['status', 'Status', 'Open and closed', STATUSES],
    ['institution', 'Institution', 'All institutions', choices.institution],
    ['country', 'Country', 'All countries', choices.country],
    ['currency', 'Currency', 'All currencies', choices.currency],
  ].map(([name, label, all, options]) => [name, label, [{ value: '', label: all }, ...options]]);
  return (
    <div className="account-filters" role="search" aria-label="Filter accounts">
      <input
        type="search"
        aria-label="Search accounts"
        placeholder="Search name or institution"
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
      {children}
    </div>
  );
}
