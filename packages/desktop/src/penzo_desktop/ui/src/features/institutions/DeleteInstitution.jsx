import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';

/** Says what deleting an institution does, and asks to confirm. */
export default function DeleteInstitution({ institution, onDelete, onCancel }) {
  return (
    <ConfirmDialog
      title={`Delete ${institution.name}`}
      icon="trash"
      confirmLabel="Delete bank or company"
      onConfirm={onDelete}
      onCancel={onCancel}
    >
      <p>Accounts that use it keep the name. It is only removed from the list.</p>
    </ConfirmDialog>
  );
}
