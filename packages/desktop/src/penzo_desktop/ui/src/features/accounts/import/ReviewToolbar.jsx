import Icon from '../../../shared/components/Icon/Icon.jsx';
import SegmentedToggle from '../../../shared/components/SegmentedToggle/SegmentedToggle.jsx';
import { FILTERS, matches } from './review.js';

/** Which rows are listed: a filter with counts and a description search, then adding a row. */
export default function ReviewToolbar({ rows, filter, search, onFilter, onSearch, onAdd }) {
  const options = FILTERS.map(([id, text]) => [
    id,
    `${text} (${rows.filter((row) => matches(row, id)).length})`,
  ]);
  return (
    <div className="import-toolbar">
      <SegmentedToggle label="Show rows" options={options} value={filter} onChange={onFilter} />
      <input
        type="search"
        aria-label="Search descriptions"
        placeholder="Search descriptions"
        value={search}
        onChange={(event) => onSearch(event.target.value)}
      />
      <button type="button" onClick={onAdd}>
        <Icon name="plus-lg" /> Add a row
      </button>
    </div>
  );
}
