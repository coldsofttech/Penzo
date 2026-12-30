import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';

/** Says what deleting an account removes, and asks for its name before doing it. */
export default function DeleteAccount({ account, contents, onDelete, onCloseInstead, onCancel }) {
  // A closed account is already kept, and a read-only one cannot be closed.
  const canClose = !account.closed_at && !account.read_only;
  return (
    <ConfirmDialog
      title={`Delete ${account.name}`}
      subtitle="This can't be undone."
      icon="trash"
      confirmLabel="Delete account"
      phrase={account.name}
      extra={canClose ? { label: 'Close account instead', onClick: onCloseInstead } : undefined}
      onConfirm={onDelete}
      onCancel={onCancel}
    >
      <p>The account is removed, along with:</p>
      <dl className="confirm-details">
        <div>
          <dt>Statements</dt>
          <dd>{contents.statements}</dd>
        </div>
        <div>
          <dt>Transactions</dt>
          <dd>{contents.transactions}</dd>
        </div>
      </dl>
      {contents.statements > 0 && (
        <p>Penzo’s copies of the statement files are deleted for good.</p>
      )}
      {canClose && (
        <p className="confirm-hint">
          <Icon name="info-circle" /> To keep the history, close the account instead.
        </p>
      )}
    </ConfirmDialog>
  );
}
