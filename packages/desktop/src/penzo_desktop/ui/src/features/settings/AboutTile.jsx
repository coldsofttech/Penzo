import Icon from '../../shared/components/Icon/Icon.jsx';

/** One fact about this installation: its icon, its name and what it is now. */
export default function AboutTile({ icon, label, children }) {
  return (
    <div className="tile">
      <span className="account-icon">
        <Icon name={icon} />
      </span>
      <dt>{label}</dt>
      <dd>{children}</dd>
    </div>
  );
}
