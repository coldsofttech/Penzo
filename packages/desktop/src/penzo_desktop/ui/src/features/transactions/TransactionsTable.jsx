import SortHeader from '../../shared/components/SortHeader/SortHeader.jsx';
import { categoryParts } from './categoryParts.js';
import { splitsDetails } from './columns.js';
import { rowIcons } from './rowIcons.js';
import { isTransfer } from './transfer.js';
import TransactionRow from './TransactionRow.jsx';

/** The page of transactions. `selection` holds the ticked ids and how to change them. */
export default function TransactionsTable(props) {
  const { items, columns, lookups, sort, onSort, selection, onEdit, onDelete, onView, onUndo } =
    props;
  const { regularAction } = props;
  const shows = (column) => columns.includes(column);
  const iconsOf = rowIcons(lookups);
  const partsOf = categoryParts(lookups.categories);
  const editable = items.filter((each) => each.editable && !each.fee_of_id);
  const all = editable.length > 0 && editable.every((each) => selection.ids.has(each.id));
  const header = (column, label) => (
    <SortHeader column={column} label={label} sort={sort} onSort={onSort} />
  );
  return (
    <table className={`accounts-table transactions-table${shows('amount') ? ' has-amount' : ''}`}>
      <thead>
        <tr>
          <th scope="col">
            <input
              type="checkbox"
              aria-label="Select all on this page"
              checked={all}
              disabled={!editable.length}
              onChange={() => selection.set(all ? [] : editable.map((each) => each.id))}
            />
          </th>
          {shows('date') && header('date', 'Date')}
          {splitsDetails(shows) ? (
            <>
              {header('merchant', 'Merchant')}
              {header('description', 'Description')}
            </>
          ) : (
            header('merchant', 'Details')
          )}
          {shows('category') && header('category', 'Category')}
          {shows('subcategory') && header('subcategory', 'Sub-category')}
          {shows('account') && header('account', 'Account')}
          {shows('note') && header('note', 'Notes')}
          {shows('currency') && header('currency', 'Currency')}
          {shows('amount') && header('amount', 'Amount')}
          <th scope="col">
            <span className="accounts-table-hidden">Actions</span>
          </th>
        </tr>
      </thead>
      <tbody>
        {items.map((row) => (
          <TransactionRow
            key={row.id}
            row={row}
            icons={iconsOf(row)}
            parts={partsOf(row)}
            transfer={isTransfer(row, lookups.categories)}
            shows={shows}
            selected={selection.ids.has(row.id)}
            onSelect={selection.toggle}
            onEdit={onEdit}
            onDelete={onDelete}
            onView={onView}
            onUndo={onUndo}
            regular={regularAction?.(row)}
          />
        ))}
      </tbody>
    </table>
  );
}
