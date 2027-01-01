import RailAccount from './RailAccount.jsx';
import RailButton from './RailButton.jsx';
import RailGroup from './RailGroup.jsx';
import RailNotifications from './RailNotifications.jsx';
import Logo from '../Logo/Logo.jsx';
import { useFree } from '../../../features/home/useFree.js';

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
  // Null until the plan is known, so the tag never flashes on Pro or Trial.
  const free = useFree() === true;
  const page = (id, label, icon, pro, shortcut = id) => (
    <RailButton
      label={label}
      icon={icon}
      shortcut={shortcut}
      expanded={expanded}
      pro={pro}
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
        {page('transactions', 'Transactions', 'receipt')}
        {page('regular-payments', 'Regular payments', 'arrow-repeat', free)}
        {page('reporting', 'Reporting', 'bar-chart')}
      </RailGroup>
      <RailGroup label="Manage" expanded={expanded}>
        {page('institutions', 'Banks & companies', 'bank')}
        {page('merchants', 'Merchants', 'shop')}
        {page('categories', 'Categories', 'tags')}
        {page('category-rules', 'Rules', 'funnel', free, 'rules')}
      </RailGroup>
      {admin && (
        <RailGroup label="Family" expanded={expanded}>
          {page('profiles', 'Profiles', 'people')}
        </RailGroup>
      )}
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
      <RailButton
        label={revealed ? 'Hide account details' : 'Show account details'}
        text={revealed ? 'Hide details' : 'Show details'}
        icon={revealed ? 'eye-slash' : 'eye'}
        shortcut="reveal"
        expanded={expanded}
        onClick={onToggleReveal}
      />
      <RailButton
        label={expanded ? 'Collapse menu' : 'Expand menu'}
        text="Collapse"
        icon={expanded ? 'chevron-double-left' : 'chevron-double-right'}
        shortcut="menu"
        expanded={expanded}
        onClick={onToggleExpanded}
      />
      <RailAccount
        profile={profile}
        admin={admin}
        view={view}
        expanded={expanded}
        onView={onView}
        onLogout={onLogout}
        theme={theme}
        onToggleTheme={onToggleTheme}
      />
    </nav>
  );
}
