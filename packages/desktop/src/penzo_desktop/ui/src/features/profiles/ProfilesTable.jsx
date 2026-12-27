import ColumnPicker from '../../shared/components/ColumnPicker/ColumnPicker.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import SortHeader from '../../shared/components/SortHeader/SortHeader.jsx';
import { useProfileColumns } from '../../hooks/useProfileColumns.js';
import { paginate } from '../../shared/paginate.js';
import { sortRows } from '../../shared/sortRows.js';
import { COLUMNS } from './columns.js';
import ProfileRow from './ProfileRow.jsx';

/** The profiles as a table that sorts by any column the profile chose to show. */
export default function ProfilesTable(props) {
  const { rows, sort, onSort, actionsFor, adminId, paging, children } = props;
  const [chosen, choose] = useProfileColumns(adminId);
  const shown = COLUMNS.filter(([column]) => chosen.includes(column));
  // A hidden column cannot be what the table is sorted by.
  const visible = sort.column === 'name' || chosen.includes(sort.column);
  const order = visible ? sort : { column: 'name', descending: false };
  const sorted = sortRows(rows, order);
  const view = paginate(sorted, paging);
  return (
    <>
      <div className="accounts-toolbar">
        {children}
        <ColumnPicker columns={COLUMNS} shown={chosen} onChange={choose} />
      </div>
      {sorted.length > 0 && (
        <table className="accounts-table" aria-label="Profiles">
          <thead>
            <tr>
              {[['name', 'Name'], ...shown].map(([column, label]) => (
                <SortHeader
                  key={column}
                  column={column}
                  label={label}
                  sort={order}
                  onSort={onSort}
                />
              ))}
              <th scope="col">
                <span className="accounts-table-hidden">Actions</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {view.shown.map(({ profile, values }) => (
              <ProfileRow
                key={profile.id}
                profile={profile}
                values={values}
                columns={shown}
                isAdmin={profile.id === adminId}
                {...actionsFor(profile)}
              />
            ))}
          </tbody>
        </table>
      )}
      <Pager total={sorted.length} view={view} paging={paging} />
    </>
  );
}
