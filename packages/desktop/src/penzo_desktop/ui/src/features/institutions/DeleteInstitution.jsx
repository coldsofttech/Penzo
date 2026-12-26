import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';

/** Says what deleting an institution does, and asks to confirm. */
export default function DeleteInstitution({ institution, onDelete, onCancel }) {
  return (
    <ConfirmDialog
      title={`Delete ${institution.name}`}
      subtitle="This can't be undone."
      icon="trash"
      confirmLabel="Delete bank or company"
      phrase={institution.name}
      onConfirm={onDelete}
      onCancel={onCancel}
    >
      <p>Accounts that use it keep the name. It is only removed from the list.</p>
    </ConfirmDialog>
  );
}
