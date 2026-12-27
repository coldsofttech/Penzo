import Icon from '../Icon/Icon.jsx';

/** A confirmation that something worked, which can be closed. */
export default function SuccessBanner({ message, onClose }) {
  if (!message) return null;
  return (
    <div className="form-success" role="status">
      <Icon name="check-circle-fill" />
      <span>{message}</span>
      <button type="button" className="banner-close" aria-label="Dismiss" onClick={onClose}>
        <Icon name="x-lg" />
      </button>
    </div>
  );
}
