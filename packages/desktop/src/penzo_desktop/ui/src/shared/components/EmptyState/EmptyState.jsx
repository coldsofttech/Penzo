import Icon from '../Icon/Icon.jsx';

export default function EmptyState({ icon, children }) {
  return (
    <div className="empty">
      <Icon name={icon} />
      <p>{children}</p>
    </div>
  );
}
