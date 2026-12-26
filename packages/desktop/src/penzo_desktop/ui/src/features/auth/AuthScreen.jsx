import { useCallback, useEffect, useState } from 'react';
import { listFamilies } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import CreateFamily from './CreateFamily.jsx';
import Recover from './Recover.jsx';
import RecoveryKey from '../../shared/components/RecoveryKey/RecoveryKey.jsx';
import SignIn from './SignIn.jsx';

/** Everything before logging in to a family. */
export default function AuthScreen({ onSignedIn }) {
  const [families, setFamilies] = useState(null);
  const [view, setView] = useState('sign-in');
  const [created, setCreated] = useState(null);
  const [message, setMessage] = useState('');
  const { run, error } = useAction();

  const load = useCallback(() => run(async () => setFamilies(await listFamilies())), [run]);
  useEffect(() => {
    load();
  }, [load]);

  const done = (text) => {
    setCreated(null);
    setView('sign-in');
    setMessage(text);
    load();
  };

  if (error) return <p role="alert">{error}</p>;
  if (families === null) return <p>Loading…</p>;
  if (created) {
    return (
      <RecoveryKey
        familyName={created.name}
        recoveryKey={created.recoveryKey}
        onConfirmed={() => done('Your family is ready. Sign in.')}
      />
    );
  }

  const creating = view === 'create' || (view === 'sign-in' && families.length === 0);
  return (
    <>
      {message && <p role="status">{message}</p>}
      {creating && <CreateFamily onCreated={setCreated} />}
      {!creating && view === 'sign-in' && <SignIn families={families} onSignedIn={onSignedIn} />}
      {view === 'recover' && <Recover onRecovered={() => done('Password reset. Sign in.')} />}
      <nav aria-label="Sign-in options">
        {view !== 'sign-in' && families.length > 0 && (
          <button type="button" onClick={() => setView('sign-in')}>
            Back to sign in
          </button>
        )}
        {!creating && view === 'sign-in' && (
          <button type="button" onClick={() => setView('create')}>
            New family
          </button>
        )}
        {view !== 'recover' && families.length > 0 && (
          <button type="button" onClick={() => setView('recover')}>
            Forgot password?
          </button>
        )}
      </nav>
    </>
  );
}
