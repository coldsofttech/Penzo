import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';

/** Asks before a profile is deleted. */
export default function ConfirmRemove({ profile, onRemove, onCancel }) {
  return (
    <ConfirmDialog
      title={`Delete ${profile.name}`}
      subtitle="This can't be undone."
      icon="trash"
      confirmLabel="Delete profile"
      phrase={profile.name}
      onConfirm={onRemove}
      onCancel={onCancel}
    >
      <p>If they have accounts, you choose what happens to them next.</p>
    </ConfirmDialog>
  );
}
