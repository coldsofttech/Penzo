import { useState } from 'react';
import { endSession } from '../../api/core/index.js';
import { exportProfile } from '../../api/exports/index.js';
import { archiveProfile } from '../../api/profiles/index.js';
import { useAction } from '../../hooks/useAction.js';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import DeleteCard from '../../shared/components/DeleteCard/DeleteCard.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Field from '../../shared/components/Field/Field.jsx';
import { useExportOffer } from '../../shared/useExportOffer.js';

const POINTS = [
  'You are signed out straight away and can no longer sign in.',
  'Nothing is erased yet, so the admin can bring your profile back with a new password.',
  'If the admin deletes it permanently, your data cannot be recovered.',
  'You can export your data first, then confirm with your password.',
];

/** Lets an adult delete their own profile. The admin then restores or erases it. */
export default function DeleteMyProfile({ profile }) {
  const [asking, setAsking] = useState(false);
  const offer = useExportOffer('profile', exportProfile);
  const [password, setPassword] = useState('');
  const { run, error, busy, clear } = useAction();

  const close = () => {
    setAsking(false);
    setPassword('');
    clear();
  };
  // The dialog stays open, so a wrong password can be typed again.
  const remove = () =>
    run(async () => {
      await archiveProfile(profile.id, password);
      endSession();
    });

  return (
    <DeleteCard
      title="Delete my profile"
      help="The family admin can restore it or delete it permanently."
      points={POINTS}
      onDelete={() => setAsking(true)}
    >
      {asking && (
        <ConfirmDialog
          title="Delete your profile"
          icon="trash"
          confirmLabel="Delete my profile"
          extra={offer.extra}
          blocked={offer.busy || busy || !password}
          onConfirm={remove}
          onCancel={close}
        >
          <p>
            You are signed out and cannot sign in again unless the admin restores your profile. If
            the admin then deletes it permanently, your data is erased and cannot be recovered.
          </p>
          <Field
            label="Your password"
            type="password"
            value={password}
            onChange={setPassword}
            autoComplete="current-password"
            required
          />
          <ErrorBanner message={error || offer.error} />
        </ConfirmDialog>
      )}
    </DeleteCard>
  );
}
