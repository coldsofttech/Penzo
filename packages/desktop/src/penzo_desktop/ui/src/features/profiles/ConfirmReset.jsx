import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';

/** Asks before a profile's password is replaced with a temporary one. */
export default function ConfirmReset({ profile, onConfirm, onCancel }) {
  return (
    <ConfirmDialog
      title={`Reset password for ${profile.name}`}
      icon="key"
      confirmLabel="Reset password"
      onConfirm={onConfirm}
      onCancel={onCancel}
    >
      <p>
        The current password stops working. You get a temporary one to pass on to {profile.name}.
      </p>
    </ConfirmDialog>
  );
}
