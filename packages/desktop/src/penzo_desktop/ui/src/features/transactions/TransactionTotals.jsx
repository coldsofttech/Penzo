import { getTotalCurrencies } from '../../api/home/index.js';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { formatAmount } from '../../shared/money.js';
import { useAnswer } from '../home/useAnswer.js';

const CARDS = [
  ['money_in_minor', 'Money in', 'arrow-down-left', 'money-in'],
  ['money_out_minor', 'Money out', 'arrow-up-right', 'money-out'],
  ['net_minor', 'Net', 'wallet2'],
];

/**
 * Money in, out and net of everything the filters match, a row of cards for each currency.
 * A `choosable` one leaves out the currencies the profile hid in Settings.
 */
export default function TransactionTotals({ totals, choosable }) {
  const { data, error } = useAnswer(choosable ? 'total-currencies' : null, getTotalCurrencies);
  // Waiting stops a hidden card from showing for a moment.
  if (choosable && !data && !error) return null;
  const hidden = new Set(data?.hidden);
  return (
    <ul className="transaction-totals" aria-label="Totals">
      {totals
        .filter((total) => !hidden.has(total.currency))
        .map((total) => (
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
