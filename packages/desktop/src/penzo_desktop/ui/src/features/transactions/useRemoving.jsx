import { useState } from 'react';
import { runAddonAction } from '../../api/addons/index.js';
import { deleteTransaction } from '../../api/transactions/transactions.js';
import UndoImportDialog from '../../shared/components/UndoImport/UndoImportDialog.jsx';
import DeleteDialog from './DeleteDialog.jsx';

/**
 * Deleting a row, and Pro's undoing of the import it came from. `onUndo` is undefined without the
 * add-on, so rows offer nothing, and `dialogs` is where the confirmations show.
 * @param {(...names: string[]) => boolean} unlocked
 */
export function useRemoving(unlocked, { categories, change, onError }) {
  const [deleting, setDeleting] = useState(null);
  const [undoing, setUndoing] = useState(null);
  const onUndo = unlocked('statements.undo') ? setUndoing : undefined;
  const dialogs = (
    <>
      {deleting && (
        <DeleteDialog
          row={deleting}
          categories={categories}
          onCancel={() => setDeleting(null)}
          onConfirm={() => {
            setDeleting(null);
            change(() => deleteTransaction(deleting.id));
          }}
        />
      )}
      {undoing && (
        <UndoImportDialog
          id={undoing.id}
          onCancel={() => setUndoing(null)}
          onError={onError}
          onConfirm={() => {
            setUndoing(null);
            change(() => runAddonAction('statements.undo', { transaction_id: undoing.id }));
          }}
        />
      )}
    </>
  );
  return { onDelete: setDeleting, onUndo, dialogs };
}
