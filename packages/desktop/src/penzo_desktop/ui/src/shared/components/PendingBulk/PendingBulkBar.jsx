import { useState } from 'react';
import ConfirmDialog from '../ConfirmDialog/ConfirmDialog.jsx';
import Icon from '../Icon/Icon.jsx';
import MergeDialog from '../MergeDialog/MergeDialog.jsx';
import PendingFailures from './PendingFailures.jsx';
import ProBadge from '../ProBadge/ProBadge.jsx';
import UpgradePrompt from '../UpgradePrompt/UpgradePrompt.jsx';
import { BULK_REVIEW } from '../UpgradePrompt/messages.js';

const entries = (count) => (count === 1 ? '1 entry' : `${count} entries`);

/**
 * Approve, merge or dismiss the ticked entries, asking first. `choices` is what they can all
 * merge into, or null when they cannot be merged together. `approve` draws its own button
 * when approving needs more than a click. When `locked`, the buttons offer Pro instead.
 */
export default function PendingBulkBar(props) {
  const { review, choices, dismissText, onApprove, onDismiss, onMerge, approve, locked } = props;
  const [task, setTask] = useState(null);
  const [asked, setAsked] = useState(false);
  const { chosen, failures } = review;
  const count = chosen.length;
  const cancel = () => setTask(null);
  const confirm = (action) => {
    cancel();
    review.run(action);
  };
  const open = (next) => (locked ? setAsked(true) : setTask(next));
  const askApprove = (kind) => open({ mode: 'approve', kind });
  const badge = locked && <ProBadge />;

  return (
    <>
      {count > 0 && (
        <div className="pending-bulk">
          <span role="status">{count} selected</span>
          {approve && !locked ? (
            approve(askApprove)
          ) : (
            <button type="button" className="button-primary" onClick={() => askApprove()}>
              <Icon name="check-lg" /> Approve selected {badge}
            </button>
          )}
          <button
            type="button"
            disabled={!choices && !locked}
            title={choices || locked ? undefined : 'Select entries of one type to merge them'}
            onClick={() => open({ mode: 'merge' })}
          >
            <Icon name="sign-merge-right" /> Merge selected {badge}
          </button>
          <button type="button" onClick={() => open({ mode: 'dismiss' })}>
            <Icon name="x-lg" /> Dismiss selected {badge}
          </button>
        </div>
      )}
      {failures.length > 0 && <PendingFailures failures={failures} />}
      {asked && (
        <UpgradePrompt title={BULK_REVIEW.title} onClose={() => setAsked(false)}>
          {BULK_REVIEW.text}
        </UpgradePrompt>
      )}
      {task?.mode === 'approve' && (
        <ConfirmDialog
          title={`Approve ${entries(count)}`}
          icon="check-lg"
          tone="accent"
          confirmLabel="Approve"
          onCancel={cancel}
          onConfirm={() => confirm((picked) => onApprove(picked, task.kind))}
        >
          <p>The whole family will be able to use them.</p>
        </ConfirmDialog>
      )}
      {task?.mode === 'dismiss' && (
        <ConfirmDialog
          title={`Dismiss ${entries(count)}`}
          icon="x-lg"
          confirmLabel="Dismiss"
          onCancel={cancel}
          onConfirm={() => confirm(onDismiss)}
        >
          <p>{dismissText}</p>
        </ConfirmDialog>
      )}
      {task?.mode === 'merge' && choices && (
        <MergeDialog
          title={`Merge ${entries(count)}`}
          choices={choices}
          onCancel={cancel}
          onSave={(into) => confirm((picked) => onMerge(picked, into))}
        />
      )}
    </>
  );
}
