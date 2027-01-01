import { useState } from 'react';
import { runAddonAction } from '../../../api/addons/index.js';
import { useAction } from '../../../hooks/useAction.js';
import { useAddonActions } from '../../../hooks/useAddonActions.js';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import UndoImportDialog from '../../../shared/components/UndoImport/UndoImportDialog.jsx';
import Icon from '../../../shared/components/Icon/Icon.jsx';
import ProBadge from '../../../shared/components/ProBadge/ProBadge.jsx';
import { balanceText } from './balance.js';
import StepActions from './StepActions.jsx';

/** What the import did, and the way to the account it went into. */
export default function ImportResult({ summary, account, currency, onDone, onNext, onOpen }) {
  const check = summary.balance_check;
  const [asking, setAsking] = useState(false);
  const [undone, setUndone] = useState(false);
  const action = useAction();
  const unlocked = useAddonActions();
  const canUndo = !undone && summary.transaction_id && unlocked('statements.undo');
  const undo = () => {
    setAsking(false);
    action.run(async () => {
      await runAddonAction('statements.undo', { transaction_id: summary.transaction_id });
      setUndone(true);
    });
  };
  const counts = [
    ['Rows reviewed', summary.rows_read],
    ['Could not be read', summary.needing_attention],
    ['Already saved before', summary.duplicates],
    ['Balance check', check.status === 'locked' ? <ProBadge /> : balanceText(check, currency)],
  ];
  return (
    <>
      <ErrorBanner message={action.error} onClose={action.clear} />
      <div className="import-card import-result">
        <span className="import-result-icon">
          <Icon name="check-lg" />
        </span>
        <h2 role="status">
          {undone
            ? 'Import undone. Nothing from this file is saved.'
            : `Saved ${summary.saved} transaction(s) to ${account.name}`}
        </h2>
        <dl className="import-confirm">
          {counts.map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
      </div>
      <StepActions>
        {canUndo && (
          <button type="button" onClick={() => setAsking(true)}>
            Undo import
          </button>
        )}
        {onNext ? (
          <button type="button" className="button-primary" onClick={onNext}>
            Continue
          </button>
        ) : (
          <>
            <button type="button" onClick={() => onOpen('transactions')}>
              Go to Transactions
            </button>
            <button type="button" className="button-primary" onClick={() => onDone(account.id)}>
              Go to {account.name}
            </button>
          </>
        )}
      </StepActions>
      {asking && (
        <UndoImportDialog
          id={summary.transaction_id}
          onCancel={() => setAsking(false)}
          onConfirm={undo}
          onError={(error) => action.run(() => Promise.reject(error))}
        />
      )}
    </>
  );
}
