import { useContext } from 'react';
import { RevealContext } from '../../shared/privacy.js';
import { useAccountColumns } from '../../hooks/useAccountColumns.js';
import AccountTableRow from './AccountTableRow.jsx';
import ColumnPicker from './ColumnPicker.jsx';
import { COLUMNS } from './columns.js';
import SortHeader from './SortHeader.jsx';
import { sortRows, tableRow } from './tableRows.js';

/** The accounts as a table that sorts by any column the profile chose to show. */
export default function AccountsTable({ accounts, sort, onSort, actionsFor, profile, children }) {
  const revealed = useContext(RevealContext);
  const [chosen, choose] = useAccountColumns(profile);
  const shown = COLUMNS.filter(([column]) => chosen.includes(column));
  // A hidden column cannot be what the table is sorted by.
  const visible = sort.column === 'name' || chosen.includes(sort.column);
  const order = visible ? sort : { column: 'name', descending: false };
  const rows = sortRows(
    accounts.map((account) => tableRow(account, revealed)),
    order,
  );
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
              {[['name', 'Name'], ...shown].map(([column, label]) => (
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
            {rows.map((row) => (
              <AccountTableRow
                key={row.account.id}
                row={row}
                columns={shown}
                {...actionsFor(row.account)}
              />
            ))}
          </tbody>
        </table>
      )}
    </>
  );
}
