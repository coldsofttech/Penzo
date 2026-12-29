import Icon from '../Icon/Icon.jsx';

/** The way back to a full list, from a page that shows only part of it. */
export default function BackPill({ label, onClick }) {
  return (
    <div className="header-actions">
      <button type="button" className="approvals-pill" onClick={onClick}>
        <Icon name="chevron-left" /> {label}
      </button>
    </div>
  );
}
