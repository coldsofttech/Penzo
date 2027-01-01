import { useCallback, useEffect, useState } from 'react';
import { getFamilyRoom, listFamilies } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import CreateFamily from './CreateFamily.jsx';
import ProBadge from '../../shared/components/ProBadge/ProBadge.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { FAMILY_LIMIT } from '../../shared/components/UpgradePrompt/messages.js';
import PenzoIntro from './PenzoIntro.jsx';
import Recover from './Recover.jsx';
import RecoveryKey from '../../shared/components/RecoveryKey/RecoveryKey.jsx';
import SignIn from './SignIn.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import { hideSplash } from '../../shared/splash.js';

/** Everything before logging in to a family. */
export default function AuthScreen({ onSignedIn }) {
  const [families, setFamilies] = useState(null);
  const [view, setView] = useState('sign-in');
  const [canAdd, setCanAdd] = useState(true);
  const [created, setCreated] = useState(null);
  const [message, setMessage] = useState('');
  const { run, error } = useAction();

  const load = useCallback(
    () =>
      run(async () => {
        const [list, room] = await Promise.all([listFamilies(), getFamilyRoom()]);
        setCanAdd(room.can_add);
        setFamilies(list);
      }),
    [run],
  );
  useEffect(() => {
    load();
  }, [load]);

  const ready = families !== null || Boolean(error);
  useEffect(() => {
    if (ready) hideSplash();
  }, [ready]);

  const done = (text) => {
    setCreated(null);
    setView('sign-in');
    setMessage(text);
    load();
  };

  if (error) return <p role="alert">{error}</p>;
  if (families === null) return <Skeleton />;
  if (created) {
    return (
      <>
        <RecoveryKey
          familyName={created.name}
          recoveryKey={created.recoveryKey}
          onConfirmed={() => done('Your family is ready. Sign in.')}
        />
        <PenzoIntro />
      </>
    );
  }

  const creating = view === 'create' || (view === 'sign-in' && families.length === 0);
  return (
    <>
      {message && <p role="status">{message}</p>}
      {creating && <CreateFamily onCreated={setCreated} />}
      {!creating && view === 'sign-in' && <SignIn families={families} onSignedIn={onSignedIn} />}
      {view === 'limit' && (
        <UpgradePrompt title={FAMILY_LIMIT.title} onClose={() => setView('sign-in')}>
          {FAMILY_LIMIT.text}
        </UpgradePrompt>
      )}
      {view === 'recover' && <Recover onRecovered={() => done('Password reset. Sign in.')} />}
      <nav aria-label="Sign-in options">
        {view !== 'sign-in' && families.length > 0 && (
          <button type="button" onClick={() => setView('sign-in')}>
            <i className="bi bi-arrow-left" aria-hidden="true" />
            Back to sign in
          </button>
        )}
        {!creating && view === 'sign-in' && (
          <button type="button" onClick={() => setView(canAdd ? 'create' : 'limit')}>
            <i className="bi bi-house-add" aria-hidden="true" />
            New family
            {!canAdd && <ProBadge />}
          </button>
        )}
        {view !== 'recover' && families.length > 0 && (
          <button type="button" onClick={() => setView('recover')}>
            <i className="bi bi-key" aria-hidden="true" />
            Forgot password?
          </button>
        )}
      </nav>
      <PenzoIntro />
    </>
  );
}
