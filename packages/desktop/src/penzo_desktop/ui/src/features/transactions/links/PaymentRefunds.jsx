import { unlinkRefund, getRefunds } from '../../../api/links/index.js';
import { useAction } from '../../../hooks/useAction.js';
import { show } from '../../../shared/components/DateField/dates.js';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import { formatAmount } from '../../../shared/money.js';
import { useAnswer } from '../../home/useAnswer.js';

const nameOf = (refund) => refund.merchant || refund.description || refund.category_name;

/** The refunds linked to a saved payment. Unlinking applies at once, then `onLinked` is told. */
export default function PaymentRefunds({ transaction, onLinked }) {
  const { id, refunded_minor: refunded, currency } = transaction;
  const { data, error } = useAnswer(id, () => getRefunds(id));
  const action = useAction();
  const failed = error || action.error;
  const unlink = (refund) =>
    action.run(async () => {
      await unlinkRefund(refund.id);
      onLinked();
    });
  return (
    <div className="field tx-wide">
      <p className="muted">{formatAmount(refunded, currency)} of this payment has been refunded.</p>
      {failed && <ErrorBanner message={failed} />}
      <ul className="review-list" aria-label="Linked refunds">
        {data?.map((refund) => (
          <li key={refund.id}>
            <span>
              <strong>{nameOf(refund)}</strong>
              <small className="muted">
                {show(refund.date)} · {refund.account_name}
              </small>
            </span>
            <strong>{formatAmount(refund.amount_minor, refund.currency)}</strong>
            {refund.editable && (
              <button
                type="button"
                aria-label={`Unlink ${nameOf(refund)} on ${show(refund.date)}`}
                disabled={action.busy}
                onClick={() => unlink(refund)}
              >
                Unlink
              </button>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
