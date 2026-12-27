import { useNotificationColumns } from '../../hooks/useNotificationColumns.js';
import ColumnPicker from '../../shared/components/ColumnPicker/ColumnPicker.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import SortHeader from '../../shared/components/SortHeader/SortHeader.jsx';
import { paginate } from '../../shared/paginate.js';
import { sortRows } from '../../shared/sortRows.js';
import { COLUMNS } from './columns.js';
import NotificationTableRow from './NotificationTableRow.jsx';
import { tableRow } from './tableRows.js';

/**
 * The notifications as a table. Until a column is picked they stay as they arrive: open ones
 * first, then newest first.
 */
export default function NotificationsTable({
  items,
  sort,
  onSort,
  profile,
  paging,
  onOpen,
  onRead,
  children,
}) {
  const [chosen, choose] = useNotificationColumns(profile);
  const shown = COLUMNS.filter(([column]) => chosen.includes(column));
  const rows = items.map(tableRow);
  // A hidden column cannot be what the table is sorted by.
  const sorted = sort.column === 'name' || chosen.includes(sort.column);
  const view = paginate(sorted ? sortRows(rows, sort) : rows, paging);
  return (
    <>
      <div className="accounts-toolbar">
        {children}
        <ColumnPicker columns={COLUMNS} shown={chosen} onChange={choose} />
      </div>
      {rows.length > 0 && (
        <table className="accounts-table" aria-label="Notifications">
          <thead>
            <tr>
              {[['name', 'Notification'], ...shown].map(([column, label]) => (
                <SortHeader
                  key={column}
                  column={column}
                  label={label}
                  sort={sort}
                  onSort={onSort}
                />
              ))}
              <th scope="col">
                <span className="accounts-table-hidden">Actions</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {view.shown.map((row) => (
              <NotificationTableRow
                key={row.item.id}
                row={row}
                columns={shown}
                onOpen={onOpen}
                onRead={onRead}
              />
            ))}
          </tbody>
        </table>
      )}
      <Pager total={rows.length} view={view} paging={paging} />
    </>
  );
}
