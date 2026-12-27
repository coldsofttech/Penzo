import { useEffect, useState } from 'react';
import { forgetPassword, hasPassword } from '../../../api/importers/index.js';

/** Says when a PDF password is remembered for the account, with a way to forget it. */
export default function SavedPassword({ accountId }) {
  const [state, setState] = useState('none');

  useEffect(() => {
    let current = true;
    hasPassword(accountId)
      .then((answer) => current && answer.saved && setState('saved'))
      // Only a convenience: reading the file says if a password is needed.
      .catch(() => {});
    return () => {
      current = false;
    };
  }, [accountId]);

  const forget = () =>
    forgetPassword(accountId)
      .then(() => setState('none'))
      .catch(() => setState('failed'));

  if (state === 'none') return null;
  return (
    <p className="import-saved-password">
      {state === 'failed'
        ? 'The saved password could not be removed.'
        : 'A PDF password is saved for this account.'}{' '}
      <button type="button" onClick={forget}>
        Forget it
      </button>
    </p>
  );
}
