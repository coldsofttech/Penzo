import { useId } from 'react';
import Icon from '../../../shared/components/Icon/Icon.jsx';

/** The card that offers to link money received to a payment. */
export default function RefundOffer({ hint, disabled, onClick }) {
  const id = useId();
  return (
    <button
      type="button"
      className="refund-card"
      aria-labelledby={`${id}-title`}
      aria-describedby={`${id}-hint`}
      disabled={disabled}
      onClick={onClick}
    >
      <span className="refund-card-icon">
        <Icon name="link-45deg" />
      </span>
      <span className="refund-card-text">
        <strong id={`${id}-title`}>Link to a payment</strong>
        <span id={`${id}-hint`}>{hint}</span>
      </span>
      <Icon name="chevron-right" />
    </button>
  );
}
