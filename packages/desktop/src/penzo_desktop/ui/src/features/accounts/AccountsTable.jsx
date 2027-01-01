import { useContext } from 'react';
import { RevealContext } from '../../shared/privacy.js';
import { useAccountColumns } from '../../hooks/useAccountColumns.js';
import AccountTableRow from './AccountTableRow.jsx';
import ColumnPicker from '../../shared/components/ColumnPicker/ColumnPicker.jsx';
import { COLUMNS } from './columns.js';
import Pager from '../../shared/components/Pager/Pager.jsx';
import SortHeader from '../../shared/components/SortHeader/SortHeader.jsx';
import { paginate } from '../../shared/paginate.js';
import { sortRows } from '../../shared/sortRows.js';
import { tableRow } from './tableRows.js';

/** The accounts as a table that sorts by any column the profile chose to show. */
export default function AccountsTable({
  accounts,
  sort,
  onSort,
  actionsFor,
  profile,
  paging,
  children,
}) {
  const revealed = useContext(RevealContext);
  const [chosen, choose] = useAccountColumns(profile);
  const shown = COLUMNS.filter(([column]) => chosen.includes(column));
  // The admin's list names each owner, in a column that cannot be hidden.
  const owned = accounts.some((account) => account.owner);
  const columns = owned ? [['owner', 'User name'], ...shown] : shown;
  // A hidden column cannot be what the table is sorted by.
  const visible = sort.column === 'name' || columns.some(([column]) => column === sort.column);
  const order = visible ? sort : { column: 'name', descending: false };
  const rows = sortRows(
    accounts.map((account) => tableRow(account, revealed)),
    order,
  );
  const view = paginate(rows, paging);
  // Other countries call their bank code something else.
  const otherCodes = rows.some((row) => row.codes.some((code) => code.name !== 'sort_code'));
  const labelled = (column, label) => (column === 'code' && otherCodes ? 'Bank code' : label);
  return (
    <>
      <div className="accounts-toolbar">
        {children}
        <ColumnPicker
          columns={COLUMNS.map(([column, label]) => [column, labelled(column, label)])}
          shown={chosen}
          onChange={choose}
        />
      </div>
      {rows.length > 0 && (
        <table className="accounts-table" aria-label="Accounts">
          <thead>
            <tr>
              {[['name', 'Name'], ...columns].map(([column, label]) => (
                <SortHeader
                  key={column}
                  column={column}
                  label={labelled(column, label)}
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
            {view.shown.map((row) => (
              <AccountTableRow
                key={row.account.id}
                row={row}
                columns={columns}
                {...actionsFor(row.account)}
              />
            ))}
          </tbody>
        </table>
      )}
      <Pager total={rows.length} view={view} paging={paging} />
    </>
  );
}
