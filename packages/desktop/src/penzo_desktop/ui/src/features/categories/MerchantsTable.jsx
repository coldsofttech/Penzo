import SortHeader from '../../shared/components/SortHeader/SortHeader.jsx';
import MerchantMenu from './MerchantMenu.jsx';
import MerchantName from './MerchantName.jsx';

/** The merchants as a table that sorts by any column the profile chose to show. */
export default function MerchantsTable({ rows, columns, sort, onSort, ...on }) {
  return (
    <table className="accounts-table" aria-label="Merchants">
      <thead>
        <tr>
          {[['name', 'Name'], ...columns].map(([column, label]) => (
            <SortHeader key={column} column={column} label={label} sort={sort} onSort={onSort} />
          ))}
          <th scope="col">
            <span className="accounts-table-hidden">Actions</span>
          </th>
        </tr>
      </thead>
      <tbody>
        {rows.map(({ merchant, icon, values }) => (
          <tr key={merchant.id}>
            <th scope="row">
              <MerchantName merchant={merchant} icon={icon} />
            </th>
            {columns.map(([column]) => (
              <td key={column}>{Reflect.get(values, column)}</td>
            ))}
            <td>
              <MerchantMenu merchant={merchant} {...on} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
