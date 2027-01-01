import { useCallback, useState } from 'react';
import { listStatements } from '../../../api/accounts/index.js';
import { runAddonAction } from '../../../api/addons/index.js';
import { useAction } from '../../../hooks/useAction.js';
import { useAddonActions } from '../../../hooks/useAddonActions.js';
import { useLoaded } from '../../../hooks/useLoaded.js';
import { useStatementViewer } from '../../../hooks/useStatementViewer.jsx';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import UndoImportDialog from '../../../shared/components/UndoImport/UndoImportDialog.jsx';
import { MissingMonths } from './MissingMonths.jsx';
import { StatementsTable } from './StatementsTable.jsx';

/**
 * The statements imported into one account, with Pro's opening, undoing and missing months.
 * `onChanged` is called after an import is undone.
 */
export function AccountStatements({ account, onChanged }) {
  const load = useCallback(() => listStatements(account.id), [account.id]);
  const { value: items, error } = useLoaded(load, null);
  const unlocked = useAddonActions();
  const viewer = useStatementViewer(unlocked);
  const action = useAction();
  const [undoing, setUndoing] = useState(null);
  const changeable = account.own !== false && !account.read_only;
  const canUndo = unlocked('statements.undo') && changeable;
  const actionsOf = (item) =>
    [
      item.has_file &&
        viewer.onView && {
          label: 'View statement',
          icon: 'file-earmark-text',
          run: () => viewer.onView({ id: item.transaction_id }),
        },
      canUndo && {
        label: 'Undo import',
        icon: 'arrow-counterclockwise',
        danger: true,
        run: () => setUndoing(item.transaction_id),
      },
    ].filter(Boolean);

  return (
    <section className="card account-transactions" aria-labelledby="account-statements">
      <div className="account-transactions-heading">
        <h2 id="account-statements">Statements</h2>
      </div>
      <ErrorBanner message={error || action.error} onClose={error ? undefined : action.clear} />
      {unlocked('statements.missing-months') && (
        <MissingMonths accountId={account.id} canChange={changeable} />
      )}
      {items?.length === 0 && <p className="muted">No statements have been imported yet.</p>}
      {items?.length > 0 && <StatementsTable items={items} actionsOf={actionsOf} />}
      {viewer.viewer}
      {undoing && (
        <UndoImportDialog
          id={undoing}
          onCancel={() => setUndoing(null)}
          onError={(failed) => action.run(() => Promise.reject(failed))}
          onConfirm={() => {
            setUndoing(null);
            action.run(async () => {
              await runAddonAction('statements.undo', { transaction_id: undoing });
              onChanged();
            });
          }}
        />
      )}
    </section>
  );
}
