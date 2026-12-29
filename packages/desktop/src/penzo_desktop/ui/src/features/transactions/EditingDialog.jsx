import { addTransaction, updateTransaction } from '../../api/transactions/index.js';
import { afterSave } from './afterSave.js';
import FeeDialog from './FeeDialog.jsx';
import TransactionDialog from './TransactionDialog.jsx';

/**
 * The open form: a new transaction, one being edited, or a transfer's fee entry. `change` runs
 * work and reloads the list, `onSaved` reloads it, and `onOpen` moves to a linked entry.
 */
export default function EditingDialog(props) {
  const { editing, accounts, lookups, change, onSaved, onClose, onOpen } = props;
  const before = editing === 'new' ? undefined : editing;
  const save = async ({ payment_id: paymentId, ...details }) => {
    const saved = before
      ? await updateTransaction(before.id, details)
      : await addTransaction(details);
    onClose();
    onSaved();
    // The transaction is saved by now, so a refusal here is only reported.
    const { merchant } = details;
    if (merchant || paymentId) {
      const merchants = lookups.savedMerchants;
      change(() => afterSave({ saved, before, merchants, merchant, paymentId }));
    }
  };

  // Keyed, so opening a linked entry starts its form afresh.
  if (before?.fee_of_id)
    return (
      <FeeDialog
        key={before.id}
        transaction={before}
        onSave={save}
        onCancel={onClose}
        onOpen={onOpen}
      />
    );
  return (
    <TransactionDialog
      key={before?.id ?? 'new'}
      transaction={before}
      accounts={accounts}
      categories={lookups.categories}
      merchants={lookups.savedMerchants}
      merchantTypes={lookups.merchantTypes}
      targets={lookups.targets}
      onCancel={onClose}
      onOpen={onOpen}
      onLinked={() => {
        onClose();
        change(() => {});
      }}
      onSave={save}
    />
  );
}
