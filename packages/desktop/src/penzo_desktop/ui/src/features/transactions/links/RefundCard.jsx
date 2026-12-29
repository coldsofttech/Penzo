import Icon from '../../../shared/components/Icon/Icon.jsx';

/** The payment a refund returns. `children` are the buttons that change the link. */
export default function RefundCard({ name, detail, amount, children }) {
  return (
    <div className="refund-card">
      <span className="refund-card-icon">
        <Icon name="link-45deg" />
      </span>
      <span className="refund-card-text">
        <strong>Refund of {name}</strong>
        <span>{detail}</span>
      </span>
      {amount && <strong className="refund-card-amount">{amount}</strong>}
      <span className="refund-card-actions">{children}</span>
    </div>
  );
}
