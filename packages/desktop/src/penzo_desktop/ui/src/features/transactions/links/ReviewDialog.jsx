import { confirmTransfer, dismissTransfer } from '../../../api/links/index.js';
import { useAction } from '../../../hooks/useAction.js';
import Dialog from '../../../shared/components/Dialog/Dialog.jsx';
import { show } from '../../../shared/components/DateField/dates.js';
import EmptyState from '../../../shared/components/EmptyState/EmptyState.jsx';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Icon from '../../../shared/components/Icon/Icon.jsx';
import { formatAmount } from '../../../shared/money.js';

// The day or days the money moved, then what each statement said, said once when they match.
const details = (item) => {
  const dates =
    item.in_date === item.date ? show(item.date) : `${show(item.date)} → ${show(item.in_date)}`;
  const said = new Set([item.from_description, item.to_description]);
  return [dates, item.card_payment && 'Card payment', ...said].filter(Boolean).join(' · ');
};

/** Each suggested pair, to confirm as a transfer or dismiss for good. */
export default function ReviewDialog({ items, onChanged, onClose, money = formatAmount }) {
  const action = useAction();
  const answer = (work, item) =>
    action.run(async () => {
      await work(item);
      onChanged();
    });
  return (
    <Dialog className="card confirm review-dialog" label="Possible transfers" onCancel={onClose}>
      <div className="confirm-header">
        <span className="confirm-icon confirm-icon--accent">
          <Icon name="arrow-left-right" />
        </span>
        <div>
          <h2>Possible transfers</h2>
          <p>Confirm the pairs that are one movement of money.</p>
        </div>
        <button type="button" className="confirm-dismiss" aria-label="Close" onClick={onClose}>
          <Icon name="x-lg" />
        </button>
      </div>
      <div className="confirm-body">
        {action.error && <ErrorBanner message={action.error} />}
        {items.length === 0 && <EmptyState icon="check-circle">Nothing left to review.</EmptyState>}
        <ul className="review-list">
          {items.map((item) => (
            <li key={`${item.out_id} ${item.in_id}`}>
              <span className="review-pair">
                <strong>
                  {item.from_account_name} → {item.to_account_name}
                </strong>
                <small className="muted">{details(item)}</small>
              </span>
              <strong className="review-amount">{money(item.amount_minor, item.currency)}</strong>
              <button
                type="button"
                className="button-primary review-answer"
                aria-label="Confirm"
                title="Confirm as a transfer"
                disabled={action.busy}
                onClick={() => answer(confirmTransfer, item)}
              >
                <Icon name="check-lg" />
              </button>
              <button
                type="button"
                className="review-answer"
                aria-label="Dismiss"
                title="Not a transfer"
                disabled={action.busy}
                onClick={() => answer(dismissTransfer, item)}
              >
                <Icon name="x-lg" />
              </button>
            </li>
          ))}
        </ul>
      </div>
    </Dialog>
  );
}
