import { formatAmount } from '../../money.js';
import ConfirmDialog from '../ConfirmDialog/ConfirmDialog.jsx';
import { show } from '../DateField/dates.js';
import { useImportOf } from './useImportOf.js';

/** Asks before everything one statement import added is deleted. */
export default function UndoImportDialog({ id, onCancel, onConfirm, onError }) {
  const found = useImportOf(id, (error) => {
    onCancel();
    onError(error);
  });
  if (!found) return null;
  const { rows, edited, amount_minor: amount, currency } = found;
  return (
    <ConfirmDialog
      title="Undo this import"
      subtitle={`${found.file_name}, imported ${show(found.imported_at.slice(0, 10))}`}
      icon="arrow-counterclockwise"
      confirmLabel="Undo import"
      phrase="confirm"
      onCancel={onCancel}
      onConfirm={onConfirm}
    >
      <p>
        {rows} transaction(s) from this statement are removed, along with Penzo’s copy of the file.
      </p>
      {edited > 0 && <p>{edited} of them have your own category, description or note.</p>}
      <p>
        The account balance goes {amount < 0 ? 'up' : 'down'} by{' '}
        {formatAmount(Math.abs(amount), currency)}.
      </p>
      <p>Importing the file again brings the transactions back.</p>
    </ConfirmDialog>
  );
}
