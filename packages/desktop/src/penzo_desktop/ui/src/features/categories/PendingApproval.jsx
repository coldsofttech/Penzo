import { useState } from 'react';
import { categoriesApi, merchantsApi, rulesApi } from '../../api/categories/index.js';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import PendingTable from './PendingTable.jsx';
import { bulkReview } from './bulkReview.js';

const APIS = { category: categoriesApi, merchant: merchantsApi, rule: rulesApi };

/** Reviews what members added: approve, merge or dismiss. */
export default function PendingApproval({ pending, pageSize, lists, onMerge, onChange }) {
  const [dismissing, setDismissing] = useState(null);
  if (!pending.length) {
    return (
      <div className="card accounts-empty">
        <EmptyState icon="check-circle">Nothing is waiting for approval.</EmptyState>
      </div>
    );
  }
  const pick = (mode, entry) => {
    if (mode === 'merge') onMerge(entry);
    else if (mode === 'dismiss') setDismissing(entry);
    else onChange(() => APIS[entry.kind].approve(entry.id));
  };
  const bulk = async (action, picked, into) => {
    let refused = null;
    await onChange(async () => {
      refused = await bulkReview(action, picked, into);
    });
    return refused;
  };
  return (
    <>
      <PendingTable
        pending={pending}
        pageSize={pageSize}
        lists={lists}
        onPick={pick}
        onBulk={bulk}
      />
      {dismissing && (
        <ConfirmDialog
          title={`Dismiss ${dismissing.name}`}
          icon="x-lg"
          confirmLabel="Dismiss"
          onCancel={() => setDismissing(null)}
          onConfirm={() => {
            setDismissing(null);
            onChange(() => APIS[dismissing.kind].dismiss(dismissing.id));
          }}
        >
          <p>It stays with whoever added it, and will not be offered for approval again.</p>
        </ConfirmDialog>
      )}
    </>
  );
}
