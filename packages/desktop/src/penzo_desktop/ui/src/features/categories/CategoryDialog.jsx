import { useState } from 'react';
import Field from '../../shared/components/Field/Field.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import EditDialog from './EditDialog.jsx';
import { CATEGORY_TYPES } from './options.js';

/** Add a category or a subcategory of `parent`, or rename `category`. */
export default function CategoryDialog({ category, parent, onSave, onCancel }) {
  const [name, setName] = useState(category?.name ?? '');
  const [type, setType] = useState('spend');
  const adding = parent ? `Add to ${parent.name}` : 'Add a category';
  return (
    <EditDialog
      title={category ? `Rename ${category.name}` : adding}
      onCancel={onCancel}
      onSave={() => onSave(category ? { name } : { name, type, parent_id: parent?.id ?? null })}
    >
      <Field label="Name" value={name} onChange={setName} maxLength={60} required />
      {!category && !parent && (
        <SelectField label="Counts as" value={type} onChange={setType} options={CATEGORY_TYPES} />
      )}
    </EditDialog>
  );
}
