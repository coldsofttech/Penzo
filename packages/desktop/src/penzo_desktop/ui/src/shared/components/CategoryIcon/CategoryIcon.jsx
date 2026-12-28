import Icon from '../Icon/Icon.jsx';

/** A category's icon in its box, the same wherever categories are listed. */
export default function CategoryIcon({ name }) {
  return (
    <span className="account-icon category-icon">
      <Icon name={name ?? 'tag'} />
    </span>
  );
}
