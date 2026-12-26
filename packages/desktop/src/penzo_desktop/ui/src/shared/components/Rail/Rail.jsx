import Icon from '../Icon/Icon.jsx';
import ThemeToggle from '../ThemeToggle/ThemeToggle.jsx';

function RailButton({ label, icon, current, onClick }) {
  return (
    <button
      type="button"
      className="rail-item"
      aria-label={label}
      aria-current={current ? 'page' : undefined}
      title={label}
      onClick={onClick}
    >
      <Icon name={icon} />
    </button>
  );
}

/** The icon rail: only what works today. */
export default function Rail({ view, admin, onView, onLogout, theme, onToggleTheme }) {
  const page = (id, label, icon) => (
    <RailButton label={label} icon={icon} current={view === id} onClick={() => onView(id)} />
  );
  return (
    <nav className="rail" aria-label="Main">
      <span className="rail-logo" aria-hidden="true">
        P
      </span>
      {page('home', 'Home', 'house-door')}
      {page('profiles', admin ? 'Profiles' : 'My profile', 'people')}
      <span className="rail-spacer" />
      <ThemeToggle theme={theme} onToggle={onToggleTheme} />
      {page('settings', 'Settings', 'gear')}
      <RailButton label="Log out" icon="lock" onClick={onLogout} />
    </nav>
  );
}
