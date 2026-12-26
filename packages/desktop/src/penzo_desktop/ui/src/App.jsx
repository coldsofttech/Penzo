import { useCallback, useEffect, useState } from 'react';
import { setLockedListener, setToken } from './api/core.js';
import { lockFamily } from './api/families.js';
import { useAction } from './shared/useAction.js';
import Avatar from './shared/components/Avatar.jsx';
import AuthScreen from './features/auth/AuthScreen.jsx';
import ProfilesScreen from './features/profiles/ProfilesScreen.jsx';
import SettingsScreen from './features/settings/SettingsScreen.jsx';

export default function App() {
  const [session, setSession] = useState(null);
  const [profile, setProfile] = useState(null);
  const [settings, setSettings] = useState(false);
  const { run, error } = useAction();

  const signedOut = useCallback(() => {
    setToken(null);
    setSession(null);
    setProfile(null);
    setSettings(false);
  }, []);

  useEffect(() => setLockedListener(signedOut), [signedOut]);

  const lock = () =>
    run(async () => {
      try {
        await lockFamily();
      } finally {
        signedOut();
      }
    });

  let screen;
  if (!session) screen = <AuthScreen onSignedIn={setSession} />;
  else if (settings) {
    screen = <SettingsScreen session={session} onSession={setSession} />;
  } else if (!profile) {
    screen = <ProfilesScreen taxRegion={session.tax_region} onChoose={setProfile} />;
  } else {
    screen = (
      <p>
        <Avatar name={profile.avatar} /> Hello, {profile.name}.
      </p>
    );
  }

  return (
    <main>
      <h1>Penzo</h1>
      {session && (
        <nav aria-label="Family">
          <span>{session.family.name}</span>
          {profile && (
            <button type="button" onClick={() => setProfile(null)}>
              Switch profile
            </button>
          )}
          <button type="button" onClick={() => setSettings(!settings)}>
            {settings ? 'Back' : 'Settings'}
          </button>
          <button type="button" onClick={lock}>
            Lock
          </button>
        </nav>
      )}
      {session?.read_only && (
        <p className="notice">This family is read-only on the current plan.</p>
      )}
      {error && <p role="alert">{error}</p>}
      {screen}
    </main>
  );
}
