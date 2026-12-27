import Icon from '../Icon/Icon.jsx';

/** The top of a page: its icon, title, a line about it and the main action. */
export default function PageHeader({ icon, title, summary, children }) {
  return (
    <header className="accounts-header">
      <span className="account-icon account-icon--header">
        <Icon name={icon} />
      </span>
      <div>
        <h1>{title}</h1>
        <p className="muted">{summary}</p>
      </div>
      {children}
    </header>
  );
}
