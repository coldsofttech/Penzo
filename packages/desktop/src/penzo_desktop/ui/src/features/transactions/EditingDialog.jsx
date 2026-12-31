import { useState } from 'react';
import { addTransaction, updateTransaction } from '../../api/transactions/index.js';
import { afterSave } from './afterSave.js';
import { countPast, updatePast } from './pastChanges.js';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import FeeDialog from './FeeDialog.jsx';
import { RegularLinkField } from './RegularLinkField.jsx';
import TransactionDialog from './TransactionDialog.jsx';

/**
 * The open form: a new transaction, one being edited, or a transfer's fee entry. `change` runs
 * work and reloads the list, `onSaved` reloads it, and `onOpen` moves to a linked entry.
 */
export default function EditingDialog(props) {
  const { editing, accounts, lookups, change, onSaved, onClose, onOpen, regular } = props;
  const before = editing === 'new' ? undefined : editing;
  // Set once a new category is saved and earlier transactions could take it too.
  const [past, setPast] = useState(null);
  // Undefined until another regular payment is picked.
  const [picked, setPicked] = useState();
  const links = regular?.choicesFor(before);
  const linked = links?.holder?.id ?? '';
  const save = async ({ payment_id: paymentId, ...details }) => {
    const saved = before
      ? await updateTransaction(before.id, details)
      : await addTransaction(details);
    const moved = before && details.category_id && details.category_id !== before.category_id;
    const count = moved ? await countPast(saved.id) : 0;
    if (count) setPast({ id: saved.id, count });
    else onClose();
    onSaved();
    if (picked !== undefined && picked !== linked) change(() => regular.move(before, picked));
    // The transaction is saved by now, so a refusal here is only reported.
    const { merchant } = details;
    if (merchant || paymentId) {
      const merchants = lookups.savedMerchants;
      change(() => afterSave({ saved, before, merchants, merchant, paymentId }));
    }
  };

  if (past)
    return (
      <ConfirmDialog
        title={`Update ${past.count} past ${past.count === 1 ? 'transaction' : 'transactions'}`}
        subtitle="Ones you categorised yourself are left as they are."
        icon="arrow-repeat"
        tone="accent"
        confirmLabel="Update"
        onConfirm={() => {
          onClose();
          change(() => updatePast(past.id));
        }}
        onCancel={onClose}
      >
        <p>Give earlier transactions from the same merchant this category too?</p>
      </ConfirmDialog>
    );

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
      extra={
        links && (
          <RegularLinkField
            payments={links.payments}
            value={picked ?? linked}
            onChoose={setPicked}
          />
        )
      }
    />
  );
}
