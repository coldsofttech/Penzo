import { useState } from 'react';
import {
  approveManyPending,
  approvePending,
  dismissManyPending,
  dismissPending,
  mergeManyPending,
  mergePending,
} from '../../api/institutions/index.js';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import MergePending from './MergePending.jsx';
import PendingTable from './PendingTable.jsx';

const BULK = {
  approve: approveManyPending,
  dismiss: dismissManyPending,
  merge: mergeManyPending,
};

/** Reviews names typed on accounts: approve, merge or dismiss. */
export default function PendingApproval(props) {
  const { pending, institutions, pageSize, onDone, onChange } = props;
  // null: the list. Otherwise { mode: 'merge' | 'dismiss', entry }.
  const [task, setTask] = useState(null);
  const cancel = () => setTask(null);
  const finish = async (work) => {
    await onDone(work);
    cancel();
  };
  const { mode, entry } = task ?? {};

  if (mode === 'merge') {
    return (
      <div className="account-panel">
        <MergePending
          pending={entry}
          institutions={institutions}
          onCancel={cancel}
          onMerge={(into) => finish(() => mergePending(entry.name, into))}
        />
      </div>
    );
  }
  if (!pending.length) {
    return (
      <div className="card accounts-empty">
        <EmptyState icon="check-circle">Nothing is waiting for approval.</EmptyState>
      </div>
    );
  }
  const bulk = async (action, names, detail) => {
    let refused = null;
    await onChange(async () => {
      const { failed } = await BULK[action](names, detail);
      refused = failed.map(({ item, message }) => ({ key: item, name: item, message }));
    });
    return refused;
  };
  // Only what the whole family can use.
  const choices = institutions
    .filter((each) => each.shared !== false)
    .map(({ name }) => ({ value: name, label: name }));
  return (
    <>
      <PendingTable
        choices={choices}
        onBulk={bulk}
        pending={pending}
        pageSize={pageSize}
        onPick={(picked, each) => setTask({ mode: picked, entry: each })}
        // Added as typed, with the account's country; either can be edited afterwards.
        onApprove={({ name, countries }, kind) =>
          onChange(() =>
            approvePending({ pending: name, name, kind, country: countries[0] ?? null }),
          )
        }
      />
      {mode === 'dismiss' && (
        <ConfirmDialog
          title={`Dismiss ${entry.name}`}
          icon="x-lg"
          confirmLabel="Dismiss name"
          onCancel={cancel}
          onConfirm={() => {
            cancel();
            onChange(() => dismissPending(entry.name));
          }}
        >
          <p>Accounts keep the name. It will not be offered for approval again.</p>
        </ConfirmDialog>
      )}
    </>
  );
}
