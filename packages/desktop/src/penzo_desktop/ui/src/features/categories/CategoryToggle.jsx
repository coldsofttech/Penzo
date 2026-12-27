import Icon from '../../shared/components/Icon/Icon.jsx';

export const CategoryIcon = ({ name }) => (
  <span className="account-icon category-icon">
    <Icon name={name ?? 'tag'} />
  </span>
);

/** A category's name, which opens and closes its subcategories. */
export default function CategoryToggle({ category, open, onToggle, children }) {
  if (!category.shown.length) {
    return (
      <span className="category-toggle category-toggle--empty">
        {/* Unseen, it only holds the arrow's space so the row lines up with the others. */}
        <Icon name="chevron-right" />
        <CategoryIcon name={category.icon} />
        <strong>{category.name}</strong>
        {children}
      </span>
    );
  }
  return (
    <button type="button" className="category-toggle" aria-expanded={open} onClick={onToggle}>
      <Icon name={open ? 'chevron-down' : 'chevron-right'} />
      <CategoryIcon name={category.icon} />
      <strong>{category.name}</strong>
      {children}
    </button>
  );
}
