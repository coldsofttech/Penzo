import { show } from '../../shared/components/DateField/dates.js';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { exponentOf, formatAmount, toMinor } from '../../shared/money.js';
import { moneyTone } from '../../shared/moneyColours.js';
import { transferTitle } from './transfer.js';

/** How the transaction will read, kept up to date as the form is filled in. */
export default function TransactionPreview({
  values,
  currency,
  account,
  category,
  other,
  transfer,
}) {
  const size = currency ? Math.abs(toMinor(values.amount, exponentOf(currency)) ?? 0) : 0;
  const moneyIn = values.direction === 'in';
  const typed = values.merchant.trim() || values.description.trim() || 'New transaction';
  const title = transferTitle(moneyIn, other) || typed;
  return (
    <section className={moneyIn ? 'tx-preview tx-preview--in' : 'tx-preview'} aria-label="Preview">
      <span className="tx-preview-icon">
        <Icon name={moneyIn ? 'arrow-down-left' : 'arrow-up-right'} />
      </span>
      <div className="tx-preview-text">
        <strong>{title}</strong>
        <span>{[category, account].filter(Boolean).join(' · ')}</span>
        <span>{values.date ? show(values.date) : 'No date'}</span>
      </div>
      {currency && (
        <span className={`tx-preview-amount ${moneyTone(moneyIn ? size : -size, transfer)}`}>
          {formatAmount(moneyIn ? size : -size, currency)}
        </span>
      )}
    </section>
  );
}
