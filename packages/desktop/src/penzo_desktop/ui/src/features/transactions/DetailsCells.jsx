import Icon from '../../shared/components/Icon/Icon.jsx';
import { splitsDetails } from './columns.js';

/** Who and what a transaction was: one Details cell, or Merchant and Description apart. */
export default function DetailsCells({ row, title, other, icon, shows }) {
  const split = splitsDetails(shows);
  return (
    <>
      <th scope="row">
        <div className="accounts-table-name">
          <span className="account-icon">
            <Icon name={icon} />
          </span>
          <span className="account-text">
            <strong>{split ? other || row.merchant || '—' : title}</strong>
            {!split && <small>{row.description}</small>}
            {row.needs_review && <small>Needs review</small>}
          </span>
        </div>
      </th>
      {split && <td className="transaction-text-cell">{row.description}</td>}
    </>
  );
}
