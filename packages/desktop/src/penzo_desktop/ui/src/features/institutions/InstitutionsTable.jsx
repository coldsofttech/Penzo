import ColumnPicker from '../../shared/components/ColumnPicker/ColumnPicker.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import SortHeader from '../../shared/components/SortHeader/SortHeader.jsx';
import { useInstitutionColumns } from '../../hooks/useInstitutionColumns.js';
import { paginate } from '../../shared/paginate.js';
import { sortRows } from '../../shared/sortRows.js';
import { COLUMNS } from './columns.js';
import InstitutionTableRow from './InstitutionTableRow.jsx';
import { tableRow } from './tableRows.js';

/** The institutions as a table that sorts by any column the profile chose to show. */
export default function InstitutionsTable(props) {
  const { institutions, sort, onSort, actionsFor, profile, paging, children } = props;
  const [chosen, choose] = useInstitutionColumns(profile);
  const shown = COLUMNS.filter(([column]) => chosen.includes(column));
  // A hidden column cannot be what the table is sorted by.
  const visible = sort.column === 'name' || chosen.includes(sort.column);
  const order = visible ? sort : { column: 'name', descending: false };
  const rows = sortRows(institutions.map(tableRow), order);
  const view = paginate(rows, paging);
  return (
    <>
      <div className="accounts-toolbar">
        {children}
        <ColumnPicker columns={COLUMNS} shown={chosen} onChange={choose} />
      </div>
      {rows.length > 0 && (
        <table className="accounts-table" aria-label="Banks and companies">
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
            {view.shown.map(({ institution, values }) => (
              <InstitutionTableRow
                key={institution.id ?? institution.name}
                institution={institution}
                values={values}
                columns={shown}
                {...actionsFor(institution)}
              />
            ))}
          </tbody>
        </table>
      )}
      <Pager total={rows.length} view={view} paging={paging} />
    </>
  );
}
