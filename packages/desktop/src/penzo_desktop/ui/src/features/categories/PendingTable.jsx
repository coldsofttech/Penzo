import { useState } from 'react';
import Icon from '../../shared/components/Icon/Icon.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import { paginate } from '../../shared/paginate.js';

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
export default function PendingTable({ pending, pageSize, onPick }) {
  const [page, setPage] = useState(0);
  const [size, setSize] = useState(null);
  const paging = { page, setPage, size: size ?? pageSize, setSize };
  const view = paginate(pending, paging);
  return (
    <>
      <table className="accounts-table pending-table" aria-label="Pending approval">
        <thead>
          <tr>
            {['Name', 'What', 'Added by', 'Actions'].map((label) => (
              <th key={label} scope="col">
                {label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {view.shown.map((each) => (
            <tr key={`${each.kind}-${each.id}`}>
              <th scope="row">
                <div className="accounts-table-name">
                  <span className="account-icon">
                    <Icon name={KINDS[each.kind][1]} />
                  </span>
                  <strong>{each.name}</strong>
                </div>
              </th>
              <td>{KINDS[each.kind][0]}</td>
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
      <Pager total={pending.length} view={view} paging={paging} />
    </>
  );
}
