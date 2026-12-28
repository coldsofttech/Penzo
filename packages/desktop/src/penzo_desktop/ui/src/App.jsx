import { Fragment, useCallback, useEffect, useState } from 'react';
import { setLoggedOutListener, setToken } from './api/core/index.js';
import { logoutFamily } from './api/families/index.js';
import { usePageSize } from './hooks/usePageSize.js';
import { useAccountsView } from './hooks/useAccountsView.js';
import { useAction } from './hooks/useAction.js';
import { useRail } from './hooks/useRail.js';
import { useTheme } from './hooks/useTheme.js';
import { RevealContext } from './shared/privacy.js';
import Rail from './shared/components/Rail/Rail.jsx';
import ThemeToggle from './shared/components/ThemeToggle/ThemeToggle.jsx';
import AccountsScreen from './features/accounts/AccountsScreen.jsx';
import AuthScreen from './features/auth/AuthScreen.jsx';
import ChoosePassword from './features/auth/ChoosePassword.jsx';
import Home from './features/home/Home.jsx';
import NotificationToast from './features/notifications/NotificationToast.jsx';
import NotificationsScreen from './features/notifications/NotificationsScreen.jsx';
import { useNotifications } from './features/notifications/useNotifications.js';
import CategoriesScreen from './features/categories/CategoriesScreen.jsx';
import MerchantsScreen from './features/categories/MerchantsScreen.jsx';
import InstitutionsScreen from './features/institutions/InstitutionsScreen.jsx';
import ProfilesScreen from './features/profiles/ProfilesScreen.jsx';
import { useOwnProfile } from './features/profiles/useOwnProfile.js';
import SettingsScreen from './features/settings/SettingsScreen.jsx';
import UpdateNotice from './features/updates/UpdateNotice.jsx';
import Logo from './shared/components/Logo/Logo.jsx';
import Skeleton from './shared/components/Skeleton/Skeleton.jsx';

// A review opens inside its own page, which stays chosen in the menu.
const RAIL_VIEW = new Map([
  ['pending', 'institutions'],
  ['category-pending', 'categories'],
  ['updates', 'settings'],
]);

export default function App() {
  const [session, setSession] = useState(null);
  const [view, setView] = useState('home');
  // Counts menu clicks, so choosing a page again starts it afresh.
  const [visit, setVisit] = useState(0);
  // Never remembered: every sign-in starts with account details hidden.
  const [revealed, setRevealed] = useState(false);
  // Window choices belong to the profile once it is fully signed in.
  const profileId = session && !session.must_change_password ? session.profile_id : null;
  const [theme, toggleTheme] = useTheme(profileId);
  const [railExpanded, toggleRail] = useRail(profileId);
  const [accountsView, setAccountsView] = useAccountsView(profileId);
  const [pageSize, setPageSize] = usePageSize(profileId);
  const { run, error } = useAction();
  const notices = useNotifications(profileId, visit);
  const own = useOwnProfile(session, view);

  const signedOut = useCallback(() => {
    setToken(null);
    setSession(null);
    setView('home');
    setRevealed(false);
  }, []);

  useEffect(() => setLoggedOutListener(signedOut), [signedOut]);

  const openPage = (id) => {
    setView(id);
    setVisit((count) => count + 1);
  };

  const logout = () =>
    run(async () => {
      try {
        await logoutFamily();
      } finally {
        signedOut();
      }
    });

  if (!session || session.must_change_password) {
    return (
      <main className="auth">
        <div className="auth-theme">
          <ThemeToggle theme={theme} onToggle={toggleTheme} />
        </div>
        <Logo />
        <h1>Penzo</h1>
        {session ? (
          <ChoosePassword
            onChanged={() => setSession({ ...session, must_change_password: false })}
            onCancel={logout}
          />
        ) : (
          <AuthScreen onSignedIn={setSession} />
        )}
      </main>
    );
  }

  let screen;
  if (view === 'settings' || view === 'updates') {
    screen = (
      <SettingsScreen
        session={session}
        onSession={setSession}
        accountsView={accountsView}
        onAccountsView={setAccountsView}
        pageSize={pageSize}
        onPageSize={setPageSize}
        initialTab={view === 'updates' ? 'about' : undefined}
      />
    );
  } else if (view === 'accounts') {
    screen = (
      <AccountsScreen
        session={session}
        view={accountsView}
        pageSize={pageSize}
        onSaved={notices.refresh}
      />
    );
  } else if (view === 'notifications') {
    screen = (
      <NotificationsScreen
        items={notices.items}
        unread={notices.unread}
        profile={session.profile_id}
        pageSize={pageSize}
        onOpen={openPage}
        onRead={notices.read}
        onReadAll={notices.readAll}
      />
    );
  } else if (view === 'institutions' || (view === 'pending' && session.is_admin)) {
    screen = (
      <InstitutionsScreen
        session={session}
        view={accountsView}
        pageSize={pageSize}
        initialTab={view === 'pending' ? 'pending' : 'all'}
        onReviewed={notices.refresh}
      />
    );
  } else if (view === 'merchants') {
    const shared = { session, pageSize, view: accountsView };
    screen = <MerchantsScreen {...shared} onReviewed={notices.refresh} />;
  } else if (view === 'categories' || view === 'category-pending') {
    screen = (
      <CategoriesScreen
        {...{ session, pageSize }}
        view={accountsView}
        initialTab={view === 'categories' ? 'categories' : 'pending'}
        onReviewed={notices.refresh}
      />
    );
  } else if (view === 'profiles' || view === 'my-profile') {
    const mine = view === 'my-profile';
    screen = <ProfilesScreen {...{ session, pageSize, mine }} view={accountsView} />;
  } else if (own.profile) {
    screen = (
      <Home profile={own.profile} familyName={session.family.name} admin={session.is_admin} />
    );
  } else {
    screen = own.error ? <p role="alert">{own.error}</p> : <Skeleton />;
  }

  return (
    <div className="shell">
      <Rail
        profile={own.profile}
        view={RAIL_VIEW.get(view) ?? view}
        notifications={notices.items}
        onRefreshNotifications={notices.refresh}
        unread={notices.unread}
        onReadNotification={notices.read}
        admin={session.is_admin}
        onView={openPage}
        onLogout={logout}
        theme={theme}
        onToggleTheme={toggleTheme}
        revealed={revealed}
        onToggleReveal={() => setRevealed((shown) => !shown)}
        expanded={railExpanded}
        onToggleExpanded={toggleRail}
      />
      <main className="page">
        {session.read_only && (
          <p className="notice">This family is read-only on the current plan.</p>
        )}
        {error && <p role="alert">{error}</p>}
        <RevealContext value={revealed}>
          <Fragment key={visit}>{screen}</Fragment>
        </RevealContext>
      </main>
      <UpdateNotice admin={session.is_admin} onOpen={openPage} />
      <NotificationToast
        arrived={notices.arrived}
        onOpen={openPage}
        onRead={notices.read}
        onClose={notices.dismiss}
      />
    </div>
  );
}
