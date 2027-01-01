import { useState } from 'react';
import { endSession } from '../../api/core/index.js';
import { exportFamily } from '../../api/exports/index.js';
import { deleteFamily, listBlockingProfiles } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import DeleteCard from '../../shared/components/DeleteCard/DeleteCard.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Field from '../../shared/components/Field/Field.jsx';
import { useExportOffer } from '../../shared/useExportOffer.js';

const POINTS = [
  'Every profile, account, transaction, statement and setting is erased.',
  'This cannot be undone. Files you already exported are not touched.',
  'Every other profile, including archived ones, must be permanently deleted first.',
  'You can export your data first, then confirm with the family password.',
];

/** The admin's way to erase the family, once every other profile is gone. */
export default function DeleteFamily({ familyName }) {
  // null until asked; then the names of the profiles in the way.
  const [blocking, setBlocking] = useState(null);
  const [password, setPassword] = useState('');
  const offer = useExportOffer('family', exportFamily);
  const { run, error, busy, clear } = useAction();

  const close = () => {
    setBlocking(null);
    setPassword('');
  };
  const ask = () => run(async () => setBlocking(await listBlockingProfiles()));
  const remove = () => {
    const typed = password;
    close();
    run(async () => {
      await deleteFamily(typed);
      endSession();
    });
  };

  return (
    <DeleteCard
      title="Delete family"
      help="Erase this family and everything in it."
      points={POINTS}
      disabled={busy}
      onDelete={ask}
    >
      {blocking?.length > 0 && (
        <ErrorBanner message={`Permanently delete these profiles first: ${blocking.join(', ')}.`} />
      )}
      <ErrorBanner message={error} onClose={clear} />
      {blocking?.length === 0 && (
        <ConfirmDialog
          title={`Delete ${familyName}`}
          subtitle="This can't be undone."
          icon="trash"
          confirmLabel="Delete family"
          extra={offer.extra}
          blocked={offer.busy || !password}
          onConfirm={remove}
          onCancel={close}
        >
          <p>
            Every account, transaction, statement, setting and profile of this family is erased.
            Files you exported are not touched.
          </p>
          <Field
            label="Family password"
            type="password"
            value={password}
            onChange={setPassword}
            autoComplete="current-password"
            required
          />
          <ErrorBanner message={offer.error} />
        </ConfirmDialog>
      )}
    </DeleteCard>
  );
}
