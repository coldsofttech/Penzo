import { useState } from 'react';
import Field from '../../shared/components/Field/Field.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import EditDialog from './EditDialog.jsx';
import { categoryOptions } from './options.js';

/** Add a merchant, or change `merchant`. */
export default function MerchantDialog({ merchant, categories, onSave, onCancel }) {
  const options = categoryOptions(categories);
  const [name, setName] = useState(merchant?.name ?? '');
  const [category, setCategory] = useState(merchant?.category_id ?? options[0]?.value ?? '');
  return (
    <EditDialog
      title={merchant ? `Edit ${merchant.name}` : 'Add a merchant'}
      onCancel={onCancel}
      onSave={() => onSave({ name, category_id: category })}
    >
      <Field label="Name" value={name} onChange={setName} maxLength={60} required />
      <SelectField label="Category" value={category} onChange={setCategory} options={options} />
    </EditDialog>
  );
}
