import { useState } from 'react';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';

/** Picks which of the account's regular payments a transaction belongs to. */
export function RegularLinkDialog({ payments, onLink, onCancel }) {
  const [chosen, setChosen] = useState('');
  return (
    <EditDialog
      className="tx-dialog"
      icon="arrow-repeat"
      title="Link to regular payment"
      submitLabel="Link"
      onCancel={onCancel}
      onSave={async () => {
        if (!chosen) throw new Error('Choose a regular payment.');
        await onLink(chosen);
      }}
    >
      <div className="tx-grid">
        <div className="tx-wide">
          <ListSelect
            label="Regular payment"
            searchable
            required
            placeholder="Choose a regular payment"
            value={chosen}
            onChoose={setChosen}
            options={payments.map((each) => ({
              value: each.id,
              label: each.name,
              icon: 'arrow-repeat',
            }))}
          />
        </div>
      </div>
    </EditDialog>
  );
}
