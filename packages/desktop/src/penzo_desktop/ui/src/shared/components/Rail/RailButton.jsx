import Icon from '../Icon/Icon.jsx';
import { keysFor } from '../../shortcuts/shortcuts.js';

/** One rail control. Collapsed it is an icon with a tooltip; expanded it also shows its text. */
export default function RailButton(props) {
  const { label, text = label, icon, shortcut, expanded, current, onClick } = props;
  const keys = keysFor(shortcut);
  const hint = keys ? `${label} (${keys})` : label;
  return (
    <button
      type="button"
      className="rail-item"
      aria-label={label}
      aria-current={current ? 'page' : undefined}
      title={expanded && !keys ? undefined : hint}
      onClick={onClick}
    >
      <Icon name={icon} />
      {expanded && <span>{text}</span>}
    </button>
  );
}
