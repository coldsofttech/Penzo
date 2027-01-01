import Icon from '../../../shared/components/Icon/Icon.jsx';

/** A linked transaction, such as the payment a refund returns. `children` are its buttons. */
export default function RefundCard({ name, title, detail, amount, children }) {
  return (
    <div className="refund-card">
      <span className="refund-card-icon">
        <Icon name="link-45deg" />
      </span>
      <span className="refund-card-text">
        <strong>{title ?? `Refund of ${name}`}</strong>
        <span>{detail}</span>
      </span>
      {amount && <strong className="refund-card-amount">{amount}</strong>}
      <span className="refund-card-actions">{children}</span>
    </div>
  );
}
