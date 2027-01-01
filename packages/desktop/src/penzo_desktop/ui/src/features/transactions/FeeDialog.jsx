import { useId, useState } from 'react';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import FeeLink from './links/FeeLink.jsx';

/** A transfer's fee entry. Its figures belong to the transfer, so only the note is changed. */
export default function FeeDialog({ transaction, onSave, onCancel, onOpen }) {
  const [note, setNote] = useState(transaction.note ?? '');
  const noteId = useId();
  return (
    <EditDialog
      className="tx-dialog"
      title="FX fee"
      subtitle="Change or remove it on its transfer. It is not counted in totals."
      onCancel={onCancel}
      onSave={() => onSave({ note: note || null })}
    >
      <div className="tx-grid">
        <FeeLink {...{ transaction, onOpen }} />
        <p className="field tx-wide">
          <label htmlFor={noteId}>Note</label>
          <textarea
            id={noteId}
            rows={2}
            maxLength={500}
            value={note}
            onChange={(event) => setNote(event.target.value)}
          />
        </p>
      </div>
    </EditDialog>
  );
}
