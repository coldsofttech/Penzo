import { useState } from 'react';
import { getNewRefundCandidates } from '../../../api/links/index.js';
import { show } from '../../../shared/components/DateField/dates.js';
import { exponentOf, formatAmount, toMinor } from '../../../shared/money.js';
import RefundCard from './RefundCard.jsx';
import RefundOffer from './RefundOffer.jsx';
import RefundPicker from './RefundPicker.jsx';

const HINT = 'Take this refund off what you spent.';

/** The payment that money being added refunds. It is only linked once the money is saved. */
export default function NewRefundLink({ values, currency, payment, onPick }) {
  const [picking, setPicking] = useState(false);
  const { account_id, amount, date, own_currency: other } = values;
  const size = toMinor(amount, exponentOf(currency));
  const ready = Boolean(account_id && date && size > 0);
  return (
    <div className="field tx-wide">
      {payment ? (
        <RefundCard
          name={payment.merchant || payment.description || payment.category_name}
          detail={`${show(payment.date)} · ${payment.account_name}`}
          amount={formatAmount(-payment.amount_minor, payment.currency)}
        >
          <button type="button" onClick={() => setPicking(true)}>
            Change
          </button>
          <button type="button" onClick={() => onPick(null)}>
            Remove
          </button>
        </RefundCard>
      ) : (
        <RefundOffer
          hint={ready ? HINT : 'Enter the amount and date first.'}
          disabled={!ready}
          onClick={() => setPicking(true)}
        />
      )}
      {picking && (
        <RefundPicker
          load={(search) =>
            getNewRefundCandidates({
              account_id,
              amount_minor: size,
              date,
              search,
              // Named only when not the account's main currency.
              ...(other ? { currency } : {}),
            })
          }
          onChoose={(chosen) => {
            onPick(chosen);
            setPicking(false);
          }}
          onClose={() => setPicking(false)}
        />
      )}
    </div>
  );
}
