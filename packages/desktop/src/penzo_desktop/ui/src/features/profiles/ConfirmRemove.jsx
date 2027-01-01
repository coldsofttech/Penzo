import { exportFamily } from '../../api/exports/index.js';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import { useExportOffer } from '../../shared/useExportOffer.js';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';

/** Asks before an archived profile is deleted for good. */
export default function ConfirmRemove({ profile, onRemove, onCancel }) {
  const offer = useExportOffer('family', exportFamily);
  return (
    <ConfirmDialog
      title={`Delete ${profile.name} permanently`}
      subtitle="This can't be undone."
      icon="trash"
      confirmLabel="Delete permanently"
      phrase={profile.name}
      extra={offer.extra}
      blocked={offer.busy}
      onConfirm={onRemove}
      onCancel={onCancel}
    >
      <p>
        Their name, date of birth, sign-in and settings are erased, along with anything they added
        that was never approved. If they have accounts, you choose what happens to them next.
      </p>
      <ErrorBanner message={offer.error} />
    </ConfirmDialog>
  );
}
