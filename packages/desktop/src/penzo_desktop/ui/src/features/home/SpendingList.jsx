import CategoryIcon from '../../shared/components/CategoryIcon/CategoryIcon.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { percent } from './slices.js';

/** Each listed slice with its icon, amount and share; with `onCategory`, a category can be chosen. */
export default function SpendingList({ slices, icons, money, active, onActive, onCategory }) {
  return (
    <ul className="spending-list">
      {slices
        .filter((slice) => !slice.unlisted)
        .map((slice) => {
          const opens = Boolean(slice.id && onCategory);
          const Row = opens ? 'button' : 'div';
          const pointing = {
            onPointerEnter: () => onActive(slice.name),
            onPointerLeave: () => onActive(''),
            onFocus: () => onActive(slice.name),
            onBlur: () => onActive(''),
          };
          return (
            <li key={slice.name} className={`tone-${slice.tone}`}>
              <Row
                className={`spending-row${active === slice.name ? ' active' : ''}`}
                {...(opens && { type: 'button', onClick: () => onCategory(slice.id) })}
                {...pointing}
              >
                <CategoryIcon name={slice.id ? icons.get(slice.id) : 'three-dots'} />
                <span className="name">{slice.name}</span>
                <strong>{money(slice.minor)}</strong>
                <span className="bar" aria-hidden="true">
                  <span style={{ width: `${slice.share}%` }} />
                </span>
                <small className="muted">{percent(slice.share)}</small>
                {opens && <Icon name="chevron-right" />}
              </Row>
            </li>
          );
        })}
    </ul>
  );
}
