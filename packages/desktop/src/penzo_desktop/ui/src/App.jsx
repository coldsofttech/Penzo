import { useCallback, useEffect, useState } from 'react';
import { setLoggedOutListener, setToken } from './api/core/index.js';
import { logoutFamily } from './api/families/index.js';
import { useAction } from './hooks/useAction.js';
import { useTheme } from './hooks/useTheme.js';
import Rail from './shared/components/Rail/Rail.jsx';
import ThemeToggle from './shared/components/ThemeToggle/ThemeToggle.jsx';
import AuthScreen from './features/auth/AuthScreen.jsx';
import ChoosePassword from './features/auth/ChoosePassword.jsx';
import Home from './features/home/Home.jsx';
import ProfilesScreen from './features/profiles/ProfilesScreen.jsx';
import { useOwnProfile } from './features/profiles/useOwnProfile.js';
import SettingsScreen from './features/settings/SettingsScreen.jsx';

export default function App() {
  const [session, setSession] = useState(null);
  const [view, setView] = useState('home');
  const [theme, toggleTheme] = useTheme();
  const { run, error } = useAction();
  const own = useOwnProfile(session, view);

  const signedOut = useCallback(() => {
    setToken(null);
    setSession(null);
    setView('home');
  }, []);

  useEffect(() => setLoggedOutListener(signedOut), [signedOut]);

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
        <span className="rail-logo" aria-hidden="true">
          P
        </span>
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
    screen = <SettingsScreen session={session} onSession={setSession} />;
  } else if (view === 'profiles') {
    screen = <ProfilesScreen session={session} />;
  } else if (own.profile) {
    screen = (
      <Home profile={own.profile} familyName={session.family.name} admin={session.is_admin} />
    );
  } else {
    screen = own.error ? <p role="alert">{own.error}</p> : <p>Loading…</p>;
  }

  const title = new Map([
    ['settings', 'Settings'],
    ['profiles', session.is_admin ? 'Profiles' : 'My profile'],
  ]).get(view);

  return (
    <div className="shell">
      <Rail
        view={view}
        admin={session.is_admin}
        onView={setView}
        onLogout={logout}
        theme={theme}
        onToggleTheme={toggleTheme}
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
        {screen}
      </main>
    </div>
  );
}
