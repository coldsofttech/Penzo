import FilterMenu from '../../shared/components/FilterMenu/FilterMenu.jsx';
import { formatBank, formatFileType, formatType } from '../../shared/statementFormats.js';
import { filterOptions, NO_FORMAT_FILTERS } from './formatFilters.js';
import { shortcutProps } from '../../shared/shortcuts/shortcuts.js';

/** A search box and a filter menu that narrow the saved statement formats. */
export default function StatementFormatFilters({ formats, filters, onChange }) {
  const set = (name, value) => onChange({ ...filters, [name]: value });
  const groups = [
    ['bank', 'Bank', 'All banks', formatBank],
    ['type', 'Account type', 'All account types', formatType],
    ['file', 'File type', 'All file types', formatFileType],
  ].map(([name, label, all, describe]) => [
    name,
    label,
    [{ value: '', label: all }, ...filterOptions(formats, describe)],
  ]);
  return (
    <div className="account-filters" role="search" aria-label="Filter statement formats">
      <input
        type="search"
        {...shortcutProps('search')}
        aria-label="Search statement formats"
        placeholder="Search name"
        value={filters.search}
        onChange={(event) => set('search', event.target.value)}
      />
      <FilterMenu
        groups={groups}
        filters={filters}
        onChange={set}
        // The search box keeps what was typed.
        onClear={() => onChange({ ...NO_FORMAT_FILTERS, search: filters.search })}
      />
    </div>
  );
}
