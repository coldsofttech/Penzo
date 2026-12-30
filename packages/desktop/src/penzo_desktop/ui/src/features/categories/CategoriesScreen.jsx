import { useState } from 'react';
import { useListState } from '../../hooks/useListState.js';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import { useAddon } from '../../shared/components/AddonSlot/useAddon.js';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { CATEGORY_LIMIT, CATEGORY_RULES } from '../../shared/components/UpgradePrompt/messages.js';
import CategoriesHeader from './CategoriesHeader.jsx';
import CategoryList from './CategoryList.jsx';
import PendingApproval from './PendingApproval.jsx';
import TaskDialogs from './TaskDialogs.jsx';
import { NO_FILTERS } from './filters.js';
import { isFull } from './limits.js';
import { useCategories } from './useCategories.js';

/** The categories, and the admin's review of what members added. */
export default function CategoriesScreen(props) {
  const { session, view = 'rows', pageSize = 10, initialTab, onReviewed, onOpen } = props;
  const admin = session.is_admin;
  const [reviewing, setReviewing] = useState(initialTab === 'pending');
  const [task, setTask] = useState(null);
  const [offering, setOffering] = useState(false);
  const rulesAddon = useAddon('category-rules');
  const list = useListState(NO_FILTERS, pageSize);
  const { data, load, run, error, clearError } = useCategories(admin);
  // Rules and merchants are reviewed on their own pages.
  const waiting = data?.pending.filter((each) => each.kind === 'category') ?? [];
  const header = (
    <CategoriesHeader
      reviewing={reviewing}
      categories={data?.categories}
      waiting={waiting.length}
      full={data ? isFull(data) : false}
      rulesLocked={rulesAddon === null}
      onRules={() => {
        if (rulesAddon) onOpen('category-rules');
        else if (rulesAddon === null) setOffering(true);
      }}
      onReview={() => setReviewing(true)}
      onBack={() => setReviewing(false)}
      onAdd={() => setTask({ type: 'category' })}
    />
  );
  if (!data) {
    return (
      <>
        {header}
        {error ? <ErrorBanner message={error} /> : <Skeleton layout={view} />}
      </>
    );
  }

  const reload = async (work) => {
    await work();
    await load();
    onReviewed?.();
  };
  const change = (work) => run(() => reload(work));
  // Adding past the plan's limit offers Pro instead of the form.
  const refused = task?.type === 'category' && !task.item && isFull(data, task.parent);

  return (
    <>
      {header}
      <ErrorBanner message={error} onClose={clearError} />
      {reviewing ? (
        <PendingApproval
          pending={waiting}
          pageSize={pageSize}
          lists={data}
          onMerge={(item) => setTask({ type: 'merge', item })}
          onChange={change}
        />
      ) : (
        <CategoryList
          categories={data.categories}
          view={view}
          profile={session.profile_id}
          state={list}
          admin={admin}
          onAdd={(parent) => setTask({ type: 'category', parent })}
          onRename={(item) => setTask({ type: 'category', item })}
          onRemove={(item) => setTask({ type: 'remove', item: { ...item, kind: 'category' } })}
        />
      )}
      {offering && (
        <UpgradePrompt title={CATEGORY_RULES.title} onClose={() => setOffering(false)}>
          {CATEGORY_RULES.text}
        </UpgradePrompt>
      )}
      {refused && (
        <UpgradePrompt title={CATEGORY_LIMIT.title} onClose={() => setTask(null)}>
          {CATEGORY_LIMIT.text}
        </UpgradePrompt>
      )}
      {task && !refused && <TaskDialogs {...{ task, data, setTask, load, run, onReviewed }} />}
    </>
  );
}
