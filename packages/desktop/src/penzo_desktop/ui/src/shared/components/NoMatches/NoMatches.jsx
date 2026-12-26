import EmptyState from '../EmptyState/EmptyState.jsx';
import Icon from '../Icon/Icon.jsx';

/** Shown when the filters leave nothing to list. */
export default function NoMatches({ title, hint, clearLabel, onClear }) {
  return (
    <div className="card accounts-empty" role="status">
      <EmptyState icon="search">{title}</EmptyState>
      <p className="muted">{hint}</p>
      <button type="button" className="button-primary" onClick={onClear}>
        <Icon name="x-lg" /> {clearLabel}
      </button>
    </div>
  );
}
