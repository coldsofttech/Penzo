import Icon from '../../../shared/components/Icon/Icon.jsx';
import ProBadge from '../../../shared/components/ProBadge/ProBadge.jsx';
import { balanceText } from './balance.js';
import StepActions from './StepActions.jsx';

/** What the import did, and the way to the account it went into. */
export default function ImportResult({ summary, account, currency, onDone, onNext }) {
  const check = summary.balance_check;
  const counts = [
    ['Rows reviewed', summary.rows_read],
    ['Could not be read', summary.needing_attention],
    ['Already saved before', summary.duplicates],
    ['Balance check', check.status === 'locked' ? <ProBadge /> : balanceText(check, currency)],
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
        {onNext ? (
          <button type="button" className="button-primary" onClick={onNext}>
            Continue
          </button>
        ) : (
          <>
            {/* A placeholder until there is a Transactions page. */}
            <button type="button" disabled title="Coming soon">
              Go to Transactions
            </button>
            <button type="button" className="button-primary" onClick={() => onDone(account.id)}>
              Go to {account.name}
            </button>
          </>
        )}
      </StepActions>
    </>
  );
}
