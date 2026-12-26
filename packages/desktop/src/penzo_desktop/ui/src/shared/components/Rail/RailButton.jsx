import Icon from '../Icon/Icon.jsx';

/** One rail control. Collapsed it is an icon with a tooltip; expanded it also shows its text. */
export default function RailButton({ label, text = label, icon, expanded, current, onClick }) {
  return (
    <button
      type="button"
      className="rail-item"
      aria-label={label}
      aria-current={current ? 'page' : undefined}
      title={expanded ? undefined : label}
      onClick={onClick}
    >
      <Icon name={icon} />
      {expanded && <span>{text}</span>}
    </button>
  );
}
