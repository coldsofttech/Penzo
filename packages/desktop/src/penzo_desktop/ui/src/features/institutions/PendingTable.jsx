import { useState } from 'react';
import Icon from '../../shared/components/Icon/Icon.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import { paginate } from '../../shared/paginate.js';
import { addedBy, countriesOf } from '../../shared/pendingText.js';
import ApproveMenu from './ApproveMenu.jsx';

const ACTIONS = [
  ['merge', 'Merge', 'sign-merge-right'],
  ['dismiss', 'Dismiss', 'x-lg'],
];

/** The names waiting for approval, newest first, each with what can be done about it. */
export default function PendingTable({ pending, pageSize, onPick, onApprove }) {
  const [page, setPage] = useState(0);
  const [size, setSize] = useState(null);
  const paging = { page, setPage, size: size ?? pageSize, setSize };
  const view = paginate(pending, paging);
  return (
    <>
      <table className="accounts-table pending-table" aria-label="Pending approval">
        <thead>
          <tr>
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
