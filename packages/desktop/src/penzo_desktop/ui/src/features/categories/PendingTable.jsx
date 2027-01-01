import { useState } from 'react';
import Icon from '../../shared/components/Icon/Icon.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import PendingBulkBar from '../../shared/components/PendingBulk/PendingBulkBar.jsx';
import Tick from '../../shared/components/PendingBulk/Tick.jsx';
import { useBulkReview } from '../../shared/components/PendingBulk/useBulkReview.js';
import SelectAll from '../../shared/components/SelectAll/SelectAll.jsx';
import Tabs from '../../shared/components/Tabs/Tabs.jsx';
import { useAddonActions } from '../../hooks/useAddonActions.js';
import { paginate } from '../../shared/paginate.js';
import { isLocked, pendingKey, sharedChoices } from './bulkReview.js';
import { useTypeFilter } from './useTypeFilter.js';

const KINDS = {
  category: ['Category', 'tags'],
  merchant: ['Merchant', 'shop'],
  rule: ['Rule', 'funnel'],
};

const ACTIONS = [
  ['approve', 'Approve', 'check-lg'],
  ['merge', 'Merge', 'sign-merge-right'],
  ['dismiss', 'Dismiss', 'x-lg'],
];

/** What waits for approval, each with what can be done about it. */
export default function PendingTable({ pending, pageSize, lists, onPick, onBulk }) {
  const [page, setPage] = useState(0);
  const [size, setSize] = useState(null);
  const paging = { page, setPage, size: size ?? pageSize, setSize };
  const filter = useTypeFilter(pending, () => setPage(0));
  const view = paginate(filter.listed, paging);
  const pageKey = `${filter.type}-${view.page}-${paging.size}`;
  const review = useBulkReview(view.shown, pendingKey, pageKey);
  const unlocked = useAddonActions();
  return (
    <>
      {filter.tabs ? <Tabs tabs={filter.tabs} tab={filter.type} onTab={filter.pick} /> : null}
      <PendingBulkBar
        locked={isLocked(review.chosen, unlocked)}
        review={review}
        choices={sharedChoices(review.chosen, lists)}
        dismissText="They stay with whoever added them, and will not be offered again."
        onApprove={(picked) => onBulk('approveMany', picked)}
        onDismiss={(picked) => onBulk('dismissMany', picked)}
        onMerge={(picked, into) => onBulk('mergeMany', picked, into)}
      />
      <table className="accounts-table pending-table" aria-label="Pending approval">
        <thead>
          <tr>
            <th scope="col" className="pending-tick">
              <SelectAll
                label="Select all on this page"
                total={view.shown.length}
                ticked={review.chosen.length}
                onChange={review.all}
              />
            </th>
            {['Name', 'What', 'Added by', 'Actions'].map((label) => (
              <th key={label} scope="col">
                {label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {view.shown.map((each) => (
            <tr key={pendingKey(each)}>
              <Tick
                name={each.name}
                checked={review.ids.has(pendingKey(each))}
                onChange={() => review.toggle(pendingKey(each))}
              />
              <th scope="row">
                <div className="accounts-table-name">
                  <span className="account-icon">
                    <Icon name={KINDS[each.kind][1]} />
                  </span>
                  <strong>{each.name}</strong>
                </div>
              </th>
              <td>{each.subcategory ? 'Subcategory' : KINDS[each.kind][0]}</td>
              <td>{each.added_by}</td>
              <td>
                {ACTIONS.filter(([mode]) => mode !== 'merge' || each.kind !== 'rule').map(
                  ([mode, label, icon]) => (
                    <button
                      key={mode}
                      type="button"
                      className={mode === 'approve' ? 'button-primary' : undefined}
                      aria-label={`${label} ${each.name}`}
                      onClick={() => onPick(mode, each)}
                    >
                      <Icon name={icon} /> {label}
                    </button>
                  ),
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <Pager total={filter.listed.length} view={view} paging={paging} />
    </>
  );
}
