import CategoryMenu from './CategoryMenu.jsx';
import CategoryToggle from './CategoryToggle.jsx';

const Private = ({ category }) =>
  category.shared ? null : <small className="muted">(only you, until approved)</small>;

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
          <Private category={category} />
        </CategoryToggle>
        <CategoryMenu category={category} {...on} />
      </div>
      {open && category.shown.length > 0 && (
        <ul className="category-children">
          {category.shown.map((child) => (
            <li key={child.id} className="category-row">
              <span className="category-name">
                {child.name} <Private category={child} />
              </span>
              <CategoryMenu category={child} {...on} />
            </li>
          ))}
        </ul>
      )}
    </li>
  );
}
