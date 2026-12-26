import RailButton from './RailButton.jsx';
import RailGroup from './RailGroup.jsx';
import RailNotifications from './RailNotifications.jsx';
import RailProfile from './RailProfile.jsx';
import ThemeToggle from '../ThemeToggle/ThemeToggle.jsx';
import Logo from '../Logo/Logo.jsx';

/** The left menu, as icons or icons with names: only what works today. */
export default function Rail(props) {
  const {
    profile,
    view,
    admin,
    onView,
    onLogout,
    theme,
    onToggleTheme,
    revealed,
    onToggleReveal,
    expanded,
    onToggleExpanded,
    notifications = [],
    onRefreshNotifications,
    unread,
    onReadNotification,
  } = props;
  const page = (id, label, icon) => (
    <RailButton
      label={label}
      icon={icon}
      expanded={expanded}
      current={view === id}
      onClick={() => onView(id)}
    />
  );
  return (
    <nav className={expanded ? 'rail rail--expanded' : 'rail'} aria-label="Main">
      <div className="rail-brand">
        <Logo />
        {expanded && <span>Penzo</span>}
      </div>
      <RailGroup label="Money" expanded={expanded}>
        {page('home', 'Overview', 'house-door')}
        {page('accounts', 'Accounts', 'wallet2')}
        {page('institutions', 'Banks & companies', 'bank')}
      </RailGroup>
      <RailGroup label="Family" expanded={expanded}>
        {page('profiles', admin ? 'Profiles' : 'My profile', 'people')}
      </RailGroup>
      <span className="rail-spacer" />
      <RailNotifications
        items={notifications}
        expanded={expanded}
        current={view === 'notifications'}
        onOpen={onView}
        onRefresh={onRefreshNotifications}
        unread={unread}
        onRead={onReadNotification}
      />
      <ThemeToggle theme={theme} onToggle={onToggleTheme} expanded={expanded} />
      <RailButton
        label={revealed ? 'Hide account details' : 'Show account details'}
        text={revealed ? 'Hide details' : 'Show details'}
        icon={revealed ? 'eye-slash' : 'eye'}
        expanded={expanded}
        onClick={onToggleReveal}
      />
      {page('settings', 'Settings', 'gear')}
      <RailButton label="Log out" icon="lock" expanded={expanded} onClick={onLogout} />
      <RailButton
        label={expanded ? 'Collapse menu' : 'Expand menu'}
        text="Collapse"
        icon={expanded ? 'chevron-double-left' : 'chevron-double-right'}
        expanded={expanded}
        onClick={onToggleExpanded}
      />
      {profile && <RailProfile profile={profile} expanded={expanded} />}
    </nav>
  );
}
