import { useState } from 'react';
import { getRefundCandidates, linkRefund, unlinkRefund } from '../../../api/links/index.js';
import { useAction } from '../../../hooks/useAction.js';
import { show } from '../../../shared/components/DateField/dates.js';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import PaymentRefunds from './PaymentRefunds.jsx';
import RefundCard from './RefundCard.jsx';
import RefundOffer from './RefundOffer.jsx';
import RefundPicker from './RefundPicker.jsx';

/**
 * What a saved transaction refunds, or has had refunded. Linking or unlinking applies at once,
 * then `onLinked` closes the form, whose values are by then out of date.
 */
export default function RefundLink({ transaction, refund, onLinked }) {
  const [picking, setPicking] = useState(false);
  const action = useAction();
  const { refund_of_id: linked, refunded_minor: refunded, amount_minor: amount } = transaction;
  if (refunded) return <PaymentRefunds {...{ transaction, onLinked }} />;
  const canLink = refund && amount > 0 && !transaction.transfer_id && transaction.editable;
  if (!linked && !canLink) return null;
  return (
    <div className="field tx-wide">
      {action.error && <ErrorBanner message={action.error} />}
      {linked ? (
        <RefundCard
          name={transaction.refund_of_name || 'a payment'}
          detail={show(transaction.refund_of_date)}
        >
          <button
            type="button"
            disabled={action.busy}
            onClick={() =>
              action.run(async () => {
                await unlinkRefund(transaction.id);
                onLinked();
              })
            }
          >
            Unlink
          </button>
        </RefundCard>
      ) : (
        <RefundOffer hint="Take this refund off what you spent." onClick={() => setPicking(true)} />
      )}
      {picking && (
        <RefundPicker
          load={(search) => getRefundCandidates(transaction.id, search)}
          busy={action.busy}
          failure={action.error}
          onChoose={(payment) =>
            action.run(async () => {
              await linkRefund(transaction.id, payment.id);
              onLinked();
            })
          }
          onClose={() => setPicking(false)}
        />
      )}
    </div>
  );
}
