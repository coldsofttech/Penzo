import { useState } from 'react';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';

/** Replace what a member added with one the family already shares. */
export default function MergeDialog({ item, choices, onSave, onCancel }) {
  const [into, setInto] = useState(choices[0]?.value ?? '');
  return (
    <EditDialog
      title={`Merge ${item.name}`}
      submitLabel="Merge"
      onSave={() => onSave(into)}
      onCancel={onCancel}
    >
      <SelectField label="Into" value={into} onChange={setInto} options={choices} required />
    </EditDialog>
  );
}
