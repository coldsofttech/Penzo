import Icon from '../../../shared/components/Icon/Icon.jsx';
import { formatMoney } from './review.js';
import StepActions from './StepActions.jsx';

function balanceText({ status, line, difference_minor: difference }, currency) {
  if (status === 'failed') {
    return `Does not add up at line ${line}, out by ${formatMoney(Math.abs(difference), currency)}`;
  }
  if (status === 'incomplete') return 'Could not check: an amount was not read';
  return status === 'passed' ? 'Passed' : 'Not checked: the file has no balances';
}

/** What the import did, and the way to the account it went into. */
export default function ImportResult({ summary, account, currency, onDone }) {
  const counts = [
    ['Rows reviewed', summary.rows_read],
    ['Could not be read', summary.needing_attention],
    ['Already saved before', summary.duplicates],
    ['Balance check', balanceText(summary.balance_check, currency)],
  ];
  return (
    <>
      <div className="import-card import-result">
        <span className="import-result-icon">
          <Icon name="check-lg" />
        </span>
        <h2 role="status">
          Saved {summary.saved} transaction(s) to {account.name}
        </h2>
        <dl className="import-confirm">
          {counts.map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
      </div>
      <StepActions>
        {/* A placeholder until there is a Transactions page. */}
        <button type="button" disabled title="Coming soon">
          Go to Transactions
        </button>
        <button type="button" className="button-primary" onClick={() => onDone(account.id)}>
          Go to {account.name}
        </button>
      </StepActions>
    </>
  );
}
