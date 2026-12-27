import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';

/** Says what archiving or restoring a profile does, and asks to confirm. */
export default function ConfirmArchive({ profile, onConfirm, onCancel }) {
  const archived = Boolean(profile.archived_at);
  const verb = archived ? 'Restore' : 'Archive';
  return (
    <ConfirmDialog
      title={`${verb} ${profile.name}`}
      icon={archived ? 'arrow-counterclockwise' : 'archive'}
      tone={archived ? 'accent' : 'danger'}
      confirmLabel={`${verb} profile`}
      onConfirm={onConfirm}
      onCancel={onCancel}
    >
      <p>
        {archived
          ? 'The profile comes back and counts towards your plan again.'
          : 'The profile and its data are kept, and you can restore it later.'}
      </p>
    </ConfirmDialog>
  );
}
