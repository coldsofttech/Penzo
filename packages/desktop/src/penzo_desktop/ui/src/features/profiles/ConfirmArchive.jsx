import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';

/** Says what deleting or restoring a profile does, and asks to confirm. */
export default function ConfirmArchive({ profile, onConfirm, onCancel }) {
  const archived = Boolean(profile.archived_at);
  const verb = archived ? 'Restore' : 'Delete';
  return (
    <ConfirmDialog
      title={`${verb} ${profile.name}`}
      icon={archived ? 'arrow-counterclockwise' : 'trash'}
      tone={archived ? 'accent' : 'danger'}
      confirmLabel={`${verb} profile`}
      onConfirm={onConfirm}
      onCancel={onCancel}
    >
      <p>
        {archived
          ? 'The profile comes back and counts towards your plan again. The old password stops working, and you get a temporary one to pass on.'
          : 'The profile is archived and can no longer sign in. Nothing is erased: you can restore it, or delete it permanently.'}
      </p>
    </ConfirmDialog>
  );
}
