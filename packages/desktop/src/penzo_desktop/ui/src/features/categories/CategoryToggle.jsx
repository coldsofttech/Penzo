import Icon from '../../shared/components/Icon/Icon.jsx';

/** A category's name, which opens and closes its subcategories. */
export default function CategoryToggle({ category, open, onToggle, children }) {
  if (!category.shown.length) {
    return (
      <span className="category-toggle category-toggle--empty">
        <strong>{category.name}</strong>
        {children}
      </span>
    );
  }
  return (
    <button type="button" className="category-toggle" aria-expanded={open} onClick={onToggle}>
      <Icon name={open ? 'chevron-down' : 'chevron-right'} />
      <strong>{category.name}</strong>
      {children}
    </button>
  );
}
