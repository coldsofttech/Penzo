import { useState } from 'react';
import Icon from '../../shared/components/Icon/Icon.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import PendingBulkBar from '../../shared/components/PendingBulk/PendingBulkBar.jsx';
import Tick from '../../shared/components/PendingBulk/Tick.jsx';
import { useBulkReview } from '../../shared/components/PendingBulk/useBulkReview.js';
import SelectAll from '../../shared/components/SelectAll/SelectAll.jsx';
import { useAddonActions } from '../../hooks/useAddonActions.js';
import { paginate } from '../../shared/paginate.js';
import { addedBy, countriesOf } from '../../shared/pendingText.js';
import ApproveMenu from './ApproveMenu.jsx';

const ACTIONS = [
  ['merge', 'Merge', 'sign-merge-right'],
  ['dismiss', 'Dismiss', 'x-lg'],
];

const nameOf = (entry) => entry.name;

/** The names waiting for approval, newest first, each with what can be done about it. */
export default function PendingTable({ pending, pageSize, choices, onPick, onApprove, onBulk }) {
  const [page, setPage] = useState(0);
  const [size, setSize] = useState(null);
  const paging = { page, setPage, size: size ?? pageSize, setSize };
  const view = paginate(pending, paging);
  const review = useBulkReview(view.shown, nameOf, `${view.page}-${paging.size}`);
  const unlocked = useAddonActions();
  return (
    <>
      <PendingBulkBar
        locked={!unlocked('institutions.bulk-approve')}
        review={review}
        choices={choices}
        dismissText="Accounts keep the names. They will not be offered for approval again."
        approve={(ask) => <ApproveMenu name="selected" onApprove={ask} />}
        onApprove={(picked, kind) => onBulk('approve', picked.map(nameOf), kind)}
        onDismiss={(picked) => onBulk('dismiss', picked.map(nameOf))}
        onMerge={(picked, into) => onBulk('merge', picked.map(nameOf), into)}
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
            {['Name', 'Country', 'Used by', 'Actions'].map((label) => (
              <th key={label} scope="col">
                {label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {view.shown.map((each) => (
            <tr key={each.name}>
              <Tick
                name={each.name}
                checked={review.ids.has(each.name)}
                onChange={() => review.toggle(each.name)}
              />
              <th scope="row">
                <div className="accounts-table-name">
                  <span className="account-icon">
                    <Icon name="bank" />
                  </span>
                  <strong>{each.name}</strong>
                </div>
              </th>
              <td>{countriesOf(each)}</td>
              <td>{addedBy(each)}</td>
              <td>
                <ApproveMenu name={each.name} onApprove={(kind) => onApprove(each, kind)} />
                {ACTIONS.map(([mode, label, icon]) => (
                  <button
                    key={mode}
                    type="button"
                    aria-label={`${label} ${each.name}`}
                    onClick={() => onPick(mode, each)}
                  >
                    <Icon name={icon} /> {label}
                  </button>
                ))}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <Pager total={pending.length} view={view} paging={paging} />
    </>
  );
}
