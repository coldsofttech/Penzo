import { Fragment, useCallback, useEffect, useState } from 'react';
import { setLoggedOutListener, setToken } from './api/core/index.js';
import { logoutFamily } from './api/families/index.js';
import { usePageSize } from './hooks/usePageSize.js';
import { useMoneyColours } from './hooks/useMoneyColours.js';
import { useAccountsView } from './hooks/useAccountsView.js';
import { useAction } from './hooks/useAction.js';
import { useRail } from './hooks/useRail.js';
import { useTheme } from './hooks/useTheme.js';
import { RevealContext } from './shared/privacy.js';
import { UpgradeContext } from './shared/upgrade.js';
import AppScreen from './AppScreen.jsx';
import Rail from './shared/components/Rail/Rail.jsx';
import ThemeToggle from './shared/components/ThemeToggle/ThemeToggle.jsx';
import { setMonthStartDay, setWeekStartDay } from './features/transactions/periods.js';
import AuthScreen from './features/auth/AuthScreen.jsx';
import ChoosePassword from './features/auth/ChoosePassword.jsx';
import NotificationToast from './features/notifications/NotificationToast.jsx';
import { useNotifications } from './features/notifications/useNotifications.js';
import { useOwnProfile } from './features/profiles/useOwnProfile.js';
import LicenseBanner from './features/license/LicenseBanner.jsx';
import UpdateNotice from './features/updates/UpdateNotice.jsx';
import Logo from './shared/components/Logo/Logo.jsx';

// A review opens inside its own page, which stays chosen in the menu.
const RAIL_VIEW = new Map([
  ['pending', 'institutions'],
  ['category-pending', 'categories'],
  ['category-rules', 'categories'],
  ['rule-pending', 'categories'],
  ['merchant-pending', 'merchants'],
  ['updates', 'settings'],
  ['license', 'settings'],
]);

export default function App() {
  const [session, setSession] = useState(null);
  const [view, setView] = useState('home');
  // Counts menu clicks, so choosing a page again starts it afresh.
  const [visit, setVisit] = useState(0);
  // What on the page was asked for, such as one account.
  const [target, setTarget] = useState(null);
  // Never remembered: every sign-in starts with account details hidden.
  const [revealed, setRevealed] = useState(false);
  // Window choices belong to the profile once it is fully signed in.
  const profileId = session && !session.must_change_password ? session.profile_id : null;
  const [theme, toggleTheme] = useTheme(profileId);
  const [railExpanded, toggleRail] = useRail(profileId);
  const [accountsView, setAccountsView] = useAccountsView(profileId);
  const [pageSize, setPageSize] = usePageSize(profileId);
  const [moneyColours, setMoneyColours] = useMoneyColours(profileId);
  const { run, error } = useAction();
  const notices = useNotifications(profileId, visit);
  const own = useOwnProfile(session, view);
  // Set while rendering, so pages drawn below already count months from it.
  setMonthStartDay(session?.month_start_day);
  setWeekStartDay(session?.week_start_day);

  const signedOut = useCallback(() => {
    setToken(null);
    setSession(null);
    setView('home');
    setRevealed(false);
  }, []);

  useEffect(() => setLoggedOutListener(signedOut), [signedOut]);

  const openPage = (id, wanted = null) => {
    setView(id);
    setTarget(wanted);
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
        <LicenseBanner view={view} admin={session.is_admin} onOpen={openPage} />
        <UpgradeContext value={{ admin: session.is_admin, open: () => openPage('plans') }}>
          <RevealContext value={revealed}>
            <Fragment key={visit}>
              <AppScreen
                {...{ view, target, session, own, notices, accountsView, pageSize }}
                onSession={setSession}
                onAccountsView={setAccountsView}
                onPageSize={setPageSize}
                moneyColours={moneyColours}
                onMoneyColours={setMoneyColours}
                onOpen={openPage}
              />
            </Fragment>
          </RevealContext>
        </UpgradeContext>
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
