import { useState } from 'react';
import { useAddon } from '../../shared/components/AddonSlot/useAddon.js';
import BackPill from '../../shared/components/BackPill/BackPill.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { CATEGORY_RULES } from '../../shared/components/UpgradePrompt/messages.js';
import PendingApproval from './PendingApproval.jsx';
import RulesSlot from './RulesSlot.jsx';
import { useCategories } from './useCategories.js';

/** The page of categorisation rules, which the Pro add-on draws, and the admin's review. */
export default function RulesScreen(props) {
  const { session, view = 'rows', pageSize = 10, initialTab, onReviewed, onBack } = props;
  const [reviewing, setReviewing] = useState(initialTab === 'pending');
  const { data, load, run, error, clearError } = useCategories(session.is_admin);
  const pending = data?.pending.filter((each) => each.kind === 'rule') ?? [];
  const reload = async (work) => {
    await work?.();
    await load();
    onReviewed?.();
  };
  const change = (work) => run(() => reload(work));
  // Without the add-on the page can still be reached by its keyboard shortcut.
  const locked = useAddon('category-rules') === null;
  // Shown until the add-on has drawn the page, so there is always a way back.
  const waiting = (
    <>
      <PageHeader icon="funnel" title="Rules" summary="How transactions are categorised">
        <BackPill label="All categories" onClick={onBack} />
      </PageHeader>
      {error ? <ErrorBanner message={error} /> : <Skeleton layout={view} />}
    </>
  );
  if (locked) {
    return (
      <>
        {waiting}
        <UpgradePrompt title={CATEGORY_RULES.title} onClose={onBack}>
          {CATEGORY_RULES.text}
        </UpgradePrompt>
      </>
    );
  }
  if (!data) return waiting;
  if (reviewing) {
    return (
      <>
        <PageHeader
          icon="hourglass-split"
          title="Rules - Pending approval"
          summary={
            pending.length === 1 ? '1 entry to review' : `${pending.length} entries to review`
          }
        >
          <BackPill label="All rules" onClick={() => setReviewing(false)} />
        </PageHeader>
        <ErrorBanner message={error} onClose={clearError} />
        <PendingApproval pending={pending} pageSize={pageSize} lists={data} onChange={change} />
      </>
    );
  }
  return (
    <RulesSlot
      categories={data.categories}
      admin={session.is_admin}
      pageSize={pageSize}
      pending={pending.length}
      onReview={() => setReviewing(true)}
      onChanged={() => change()}
      onBack={onBack}
      fallback={waiting}
    />
  );
}
