import Icon from '../Icon/Icon.jsx';

/**
 * The top of a card: its icon, title and a line saying what it is for.
 * With `onBack`, a back button takes the icon's place.
 */
export default function CardHeading({ icon, title, help, onBack }) {
  return (
    <div className="card-heading">
      {onBack ? (
        <button
          type="button"
          className="account-icon back-button"
          aria-label="Back"
          onClick={onBack}
        >
          <Icon name="arrow-left" />
        </button>
      ) : (
        <span className="account-icon">
          <Icon name={icon} />
        </span>
      )}
      <div>
        <h2>{title}</h2>
        <p className="muted">{help}</p>
      </div>
    </div>
  );
}
