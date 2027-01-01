import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import { show } from '../../shared/components/DateField/dates.js';
import Icon from '../../shared/components/Icon/Icon.jsx';
import Converted from '../../shared/components/ShowIn/Converted.jsx';
import { formatAmount } from '../../shared/money.js';
import { moneyTone } from '../../shared/moneyColours.js';
import { transferTitle } from './transfer.js';
import DetailsCells from './DetailsCells.jsx';

/** One transaction. Another profile's, or one on a read-only account, can only be looked at. */
export default function TransactionRow(props) {
  const { row, transfer, icons, parts, shows, selected, onSelect, onEdit, onDelete } = props;
  const { onView, onUndo, regular } = props;
  const other = transferTitle(row.amount_minor > 0, row.transfer_account_name);
  // A fee entry only records part of its transfer, so it is shown muted and not ticked.
  const fee = Boolean(row.fee_of_id);
  const title = other || row.merchant || row.description || 'Transaction';
  const actions = [
    row.editable && { label: 'Edit', icon: 'pencil', run: () => onEdit(row) },
    row.has_statement &&
      onView && { label: 'View statement', icon: 'file-earmark-text', run: () => onView(row) },
    regular,
    row.editable &&
      // Money another profile sent can only be removed where this account's statement lists it.
      (row.imported || !row.transfer_received) && {
        label: 'Delete',
        icon: 'trash',
        danger: true,
        run: () => onDelete(row),
      },
    row.editable &&
      row.imported &&
      onUndo && {
        label: 'Undo import',
        icon: 'arrow-counterclockwise',
        danger: true,
        run: () => onUndo(row),
      },
  ].filter(Boolean);
  return (
    <tr>
      <td>
        {row.editable && !fee && (
          <input
            type="checkbox"
            aria-label={`Select ${title} on ${show(row.date)}`}
            checked={selected}
            onChange={() => onSelect(row.id)}
          />
        )}
      </td>
      {shows('date') && <td>{show(row.date)}</td>}
      <DetailsCells row={row} title={title} other={other} icon={icons.merchant} shows={shows} />
      {shows('category') && (
        <td>
          <span className="transaction-tag">
            {/* With its own column, the subcategory leaves only the category here. */}
            <Icon name={shows('subcategory') ? parts.icon : icons.category} />{' '}
            {shows('subcategory') ? parts.name : row.category_name}
          </span>
        </td>
      )}
      {shows('subcategory') && (
        <td>
          {parts.sub && (
            <span className="transaction-tag">
              <Icon name={parts.subIcon} /> {parts.sub}
            </span>
          )}
        </td>
      )}
      {shows('account') && (
        <td>
          <span className="transaction-tag">
            <Icon name={icons.account} /> {row.account_name}
          </span>
        </td>
      )}
      {shows('note') && <td className="transaction-text-cell">{row.note}</td>}
      {shows('currency') && <td>{row.currency}</td>}
      {shows('amount') && (
        <td className={`amount ${fee ? 'muted' : moneyTone(row.amount_minor, transfer)}`}>
          {formatAmount(row.amount_minor, row.currency)}
          <Converted id={row.id} currency={row.currency} />
        </td>
      )}
      <td>
        <div className="transaction-actions">
          {row.has_statement && onView && (
            <button
              type="button"
              className="menu-toggle"
              aria-label={`View statement for ${title} on ${show(row.date)}`}
              title="View statement"
              onClick={() => onView(row)}
            >
              <Icon name="paperclip" />
            </button>
          )}
          {actions.length > 0 && (
            <ActionsMenu label={`Actions for ${title} on ${show(row.date)}`} actions={actions} />
          )}
        </div>
      </td>
    </tr>
  );
}
