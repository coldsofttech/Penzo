import Icon from '../Icon/Icon.jsx';
import ProBadge from '../ProBadge/ProBadge.jsx';
import { keysFor } from '../../shortcuts/shortcuts.js';

/** One rail control. Collapsed it is an icon with a tooltip; expanded it also shows its text. */
export default function RailButton(props) {
  const { label, text = label, icon, shortcut, expanded, current, onClick, pro } = props;
  const keys = keysFor(shortcut);
  const named = keys ? `${label} (${keys})` : label;
  // Collapsed there is no room for the tag, so the tooltip says it instead.
  const hint = pro && !expanded ? `${named} · Pro` : named;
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
      {pro && expanded && <ProBadge />}
    </button>
  );
}
