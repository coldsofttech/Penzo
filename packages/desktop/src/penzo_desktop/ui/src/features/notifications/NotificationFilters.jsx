import FilterMenu from '../../shared/components/FilterMenu/FilterMenu.jsx';
import { NO_FILTERS } from './filters.js';
import { shortcutProps } from '../../shared/shortcuts/shortcuts.js';

const GROUPS = [
  [
    'status',
    'Status',
    [
      { value: '', label: 'Open and resolved' },
      { value: 'open', label: 'Open' },
      { value: 'resolved', label: 'Resolved' },
    ],
  ],
  [
    'read',
    'Read',
    [
      { value: '', label: 'Read and unread' },
      { value: 'unread', label: 'Unread' },
      { value: 'read', label: 'Read' },
    ],
  ],
];

/** A search box and a filter menu that narrow the list of notifications. */
export default function NotificationFilters({ filters, onChange }) {
  const set = (name, value) => onChange({ ...filters, [name]: value });
  return (
    <div className="account-filters" role="search" aria-label="Filter notifications">
      <input
        type="search"
        {...shortcutProps('search')}
        aria-label="Search notifications"
        placeholder="Search notifications"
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
