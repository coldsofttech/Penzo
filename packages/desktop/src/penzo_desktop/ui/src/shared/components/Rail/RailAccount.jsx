import RailButton from './RailButton.jsx';
import useRailPopup from './useRailPopup.js';
import Avatar from '../Avatar/Avatar.jsx';
import ThemeToggle from '../ThemeToggle/ThemeToggle.jsx';
import usePlanLabel from './usePlanLabel.js';

/** The avatar at the foot of the menu: who is signed in, and a drop-down of their own actions. */
export default function RailAccount(props) {
  const { profile, admin, view, expanded, onView, onLogout, theme, onToggleTheme } = props;
  const { place, toggle, close, containerProps } = useRailPopup();
  const planLabel = usePlanLabel(admin && Boolean(place));
  // Log out must be reachable even while the profile is loading or has failed to load.
  const name = profile?.name ?? 'Account';
  const role = admin ? 'Admin' : 'Member';
  const go = (next) => {
    close();
    onView(next);
  };
  const page = (id, label, icon) => (
    <RailButton
      label={label}
      icon={icon}
      shortcut={id}
      expanded
      current={view === id}
      onClick={() => go(id)}
    />
  );
  return (
    <div className="rail-account" {...containerProps}>
      <button
        type="button"
        className="rail-profile"
        aria-label={profile ? `Account menu for ${name}` : 'Account menu'}
        aria-expanded={Boolean(place)}
        aria-current={
          ['settings', 'my-profile', 'remote', 'plans', 'license', 'help'].includes(view)
            ? 'page'
            : undefined
        }
        title={expanded ? undefined : name}
        onClick={toggle}
      >
        <Avatar name={profile?.avatar} />
        {expanded && <span>{name}</span>}
      </button>
      {place && (
        // Keeps focus where it is, as not every webview focuses a clicked button.
        <div
          className="rail-popup rail-menu"
          style={place}
          role="presentation"
          onMouseDown={(event) => event.preventDefault()}
        >
          <header>
            <Avatar name={profile?.avatar} />
            <span className="rail-popup-text">
              <strong>{name}</strong>
              <small>{role}</small>
            </span>
          </header>
          {page('my-profile', 'My profile', 'person')}
          {profile && profile.type !== 'junior' && page('remote', 'Remote', 'phone')}
          {admin && planLabel && page('plans', planLabel, 'gem')}
          <ThemeToggle theme={theme} onToggle={onToggleTheme} expanded />
          {page('settings', 'Settings', 'gear')}
          <RailButton label="Log out" icon="lock" shortcut="signout" expanded onClick={onLogout} />
        </div>
      )}
    </div>
  );
}
