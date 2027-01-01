import { useState } from 'react';
import { useListState } from '../../hooks/useListState.js';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { MERCHANT_LIMIT } from '../../shared/components/UpgradePrompt/messages.js';
import MerchantList from './MerchantList.jsx';
import MerchantsHeader from './MerchantsHeader.jsx';
import PendingApproval from './PendingApproval.jsx';
import TaskDialogs from './TaskDialogs.jsx';
import { isMerchantsFull } from './limits.js';
import { NO_MERCHANT_FILTERS } from './merchantList.js';
import { useCategories } from './useCategories.js';

/** The merchants Penzo ships and those the family added. */
export default function MerchantsScreen(props) {
  const { session, view = 'rows', pageSize = 10, initialTab, onReviewed } = props;
  const admin = session.is_admin;
  const [task, setTask] = useState(null);
  const [reviewing, setReviewing] = useState(initialTab === 'pending');
  const list = useListState(NO_MERCHANT_FILTERS, pageSize);
  const { data, load, run, error, clearError } = useCategories(admin);
  const full = data ? isMerchantsFull(data) : false;
  // Adding past the plan's limit offers Pro instead of the form.
  const refused = full && task?.type === 'merchant' && !task.item;
  const waiting = data?.pending.filter((each) => each.kind === 'merchant') ?? [];
  const change = (work) =>
    run(async () => {
      await work();
      await load();
      onReviewed?.();
    });
  return (
    <>
      <MerchantsHeader
        reviewing={reviewing}
        merchants={data?.merchants}
        waiting={waiting.length}
        full={full}
        onReview={() => setReviewing(true)}
        onBack={() => setReviewing(false)}
        onAdd={() => setTask({ type: 'merchant' })}
      />
      <ErrorBanner message={error} onClose={clearError} />
      {data && reviewing && (
        <PendingApproval
          pending={waiting}
          pageSize={pageSize}
          lists={data}
          onMerge={(item) => setTask({ type: 'merge', item })}
          onChange={change}
        />
      )}
      {data && !reviewing && (
        <MerchantList
          merchants={data.merchants}
          categories={data.categories}
          types={data.types}
          view={view}
          profile={session.profile_id}
          state={list}
          admin={admin}
          onEdit={(item) => setTask({ type: 'merchant', item })}
          onRemove={(item) => setTask({ type: 'remove', item: { ...item, kind: 'merchant' } })}
        />
      )}
      {!data && !error && <Skeleton layout={view} />}
      {refused && (
        <UpgradePrompt title={MERCHANT_LIMIT.title} onClose={() => setTask(null)}>
          {MERCHANT_LIMIT.text}
        </UpgradePrompt>
      )}
      {task && !refused && <TaskDialogs {...{ task, data, setTask, load, run, onReviewed }} />}
    </>
  );
}
