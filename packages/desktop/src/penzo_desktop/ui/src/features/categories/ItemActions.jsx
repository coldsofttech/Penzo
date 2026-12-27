import Icon from '../../shared/components/Icon/Icon.jsx';

/** The buttons beside one item. `actions` holds `[label, icon, onClick]`. */
export default function ItemActions({ name, actions }) {
  return (
    <span className="category-actions">
      {actions.map(([label, icon, onClick]) => (
        <button key={label} type="button" aria-label={`${label} ${name}`} onClick={onClick}>
          <Icon name={icon} /> {label}
        </button>
      ))}
    </span>
  );
}
