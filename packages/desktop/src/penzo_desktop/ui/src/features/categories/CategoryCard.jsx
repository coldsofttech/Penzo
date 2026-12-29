import CategoryMenu from './CategoryMenu.jsx';
import CategoryToggle from './CategoryToggle.jsx';
import CategoryIcon from '../../shared/components/CategoryIcon/CategoryIcon.jsx';
import PrivateNote from '../../shared/components/PrivateNote/PrivateNote.jsx';

/** One category as a card that opens to its subcategories. */
export default function CategoryCard({ category, open, onToggle, ...on }) {
  const count = category.children.length;
  return (
    <li className="category-card">
      <div className="category-row">
        <CategoryToggle category={category} open={open} onToggle={onToggle}>
          <span className="category-count">
            {count === 1 ? '1 subcategory' : `${count} subcategories`}
          </span>
          <PrivateNote item={category} />
        </CategoryToggle>
        <CategoryMenu category={category} {...on} />
      </div>
      {open && category.shown.length > 0 && (
        <ul className="category-children">
          {category.shown.map((child) => (
            <li key={child.id} className="category-row">
              <span className="category-name">
                <CategoryIcon name={child.icon} />
                {child.name} <PrivateNote item={child} />
              </span>
              <CategoryMenu category={child} {...on} />
            </li>
          ))}
        </ul>
      )}
    </li>
  );
}
