import Icon from '../Icon/Icon.jsx';

/** A warning about something that failed on a page, which can be closed. */
export default function ErrorBanner({ message, onClose }) {
  if (!message) return null;
  return (
    <div className="form-error" role="alert">
      <Icon name="exclamation-triangle-fill" />
      <span>{message}</span>
      <button type="button" className="banner-close" aria-label="Dismiss" onClick={onClose}>
        <Icon name="x-lg" />
      </button>
    </div>
  );
}
