import { Fragment, useCallback, useEffect, useState } from 'react';
import { setLoggedOutListener, setToken } from './api/core/index.js';
import { logoutFamily } from './api/families/index.js';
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
import InstitutionsScreen from './features/institutions/InstitutionsScreen.jsx';
import ProfilesScreen from './features/profiles/ProfilesScreen.jsx';
import { useOwnProfile } from './features/profiles/useOwnProfile.js';
import SettingsScreen from './features/settings/SettingsScreen.jsx';
import Logo from './shared/components/Logo/Logo.jsx';
import Skeleton from './shared/components/Skeleton/Skeleton.jsx';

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
  const { run, error } = useAction();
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
  if (view === 'settings') {
    screen = (
      <SettingsScreen
        session={session}
        onSession={setSession}
        accountsView={accountsView}
        onAccountsView={setAccountsView}
      />
    );
  } else if (view === 'accounts') {
    screen = <AccountsScreen session={session} view={accountsView} />;
  } else if (view === 'institutions' && session.is_admin) {
    screen = <InstitutionsScreen />;
  } else if (view === 'profiles') {
    screen = <ProfilesScreen session={session} />;
  } else if (own.profile) {
    screen = (
      <Home profile={own.profile} familyName={session.family.name} admin={session.is_admin} />
    );
  } else {
    screen = own.error ? <p role="alert">{own.error}</p> : <Skeleton />;
  }

  const title = new Map([
    ['settings', 'Settings'],
    ['institutions', 'Banks & companies'],
    ['profiles', session.is_admin ? 'Profiles' : 'My profile'],
  ]).get(view);

  return (
    <div className="shell">
      <Rail
        profile={own.profile}
        view={view}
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
        {title && (
          <header className="page-header">
            <h1>{title}</h1>
          </header>
        )}
        <RevealContext value={revealed}>
          <Fragment key={visit}>{screen}</Fragment>
        </RevealContext>
      </main>
    </div>
  );
}
