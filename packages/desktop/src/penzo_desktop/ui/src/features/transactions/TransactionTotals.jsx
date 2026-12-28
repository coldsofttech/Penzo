import Icon from '../../shared/components/Icon/Icon.jsx';
import { formatAmount } from '../../shared/money.js';

const CARDS = [
  ['money_in_minor', 'Money in', 'arrow-down-left', 'money-in'],
  ['money_out_minor', 'Money out', 'arrow-up-right', 'money-out'],
  ['net_minor', 'Net', 'wallet2'],
];

/** Money in, out and net of everything the filters match, a row of cards for each currency. */
export default function TransactionTotals({ totals }) {
  return (
    <ul className="transaction-totals" aria-label="Totals">
      {totals.map((total) => (
        <li key={total.currency}>
          {CARDS.map(([name, label, icon, tone]) => (
            <div key={name} className="card">
              <span className="account-icon">
                <Icon name={icon} />
              </span>
              <span className="account-text">
                <small>
                  {label} · {total.currency}
                </small>
                <strong className={tone}>
                  {formatAmount(Reflect.get(total, name), total.currency)}
                </strong>
              </span>
            </div>
          ))}
        </li>
      ))}
    </ul>
  );
}
