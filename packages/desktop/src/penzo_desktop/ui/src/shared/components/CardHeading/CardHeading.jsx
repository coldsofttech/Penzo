import Icon from '../Icon/Icon.jsx';

/** The top of a card: its icon, title and a line saying what it is for. */
export default function CardHeading({ icon, title, help }) {
  return (
    <div className="card-heading">
      <span className="account-icon">
        <Icon name={icon} />
      </span>
      <div>
        <h2>{title}</h2>
        <p className="muted">{help}</p>
      </div>
    </div>
  );
}
