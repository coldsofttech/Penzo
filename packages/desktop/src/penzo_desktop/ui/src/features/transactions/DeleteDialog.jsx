import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import { useImportOf } from '../../shared/components/UndoImport/useImportOf.js';
import { formatAmount } from '../../shared/money.js';
import { moneyTone } from '../../shared/moneyColours.js';
import { isTransfer } from './transfer.js';

/** What deleting does, to this account and to the other side of a transfer. */
function Effect({ row }) {
  const { account_name: name, transfer_account_name: other } = row;
  if (!row.transfer_id) return <p>It is removed from {name} and its balance.</p>;
  if (row.transfer_other_kept) {
    return (
      <p>
        It is removed from {name} and its balance. The other side
        {other ? ` in ${other}` : ''} is kept, and is no longer linked.
      </p>
    );
  }
  return (
    <p>
      This is a transfer. It is removed from both {name} and {other}, and their balances.
    </p>
  );
}

export default function DeleteDialog({ row, categories, onCancel, onConfirm }) {
  const found = useImportOf(row.imported ? row.id : null);
  return (
    <ConfirmDialog
      title="Delete this transaction"
      subtitle={
        <span className={moneyTone(row.amount_minor, isTransfer(row, categories))}>
          {formatAmount(row.amount_minor, row.currency)}
        </span>
      }
      icon="trash"
      confirmLabel="Delete"
      phrase="confirm"
      onCancel={onCancel}
      onConfirm={onConfirm}
    >
      <Effect row={row} />
      <p>
        The balance of {row.account_name} goes {row.amount_minor < 0 ? 'up' : 'down'} by{' '}
        {formatAmount(Math.abs(row.amount_minor), row.currency)}.
      </p>
      {row.imported && <p>Importing its statement again brings it back.</p>}
      {found?.rows === 1 && (
        <p>
          This is the last transaction from {found.file_name}. Penzo’s copy of the file is deleted
          too.
        </p>
      )}
    </ConfirmDialog>
  );
}
