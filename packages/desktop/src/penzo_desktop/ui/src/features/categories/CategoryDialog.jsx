import { useState } from 'react';
import Field from '../../shared/components/Field/Field.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import IconPicker from './IconPicker.jsx';
import { CATEGORY_TYPES } from './options.js';

/** Add a category or a subcategory of `parent`, or rename `category`. */
export default function CategoryDialog({ category, parent, onSave, onCancel }) {
  const [name, setName] = useState(category?.name ?? '');
  const [type, setType] = useState('spend');
  const [icon, setIcon] = useState(category?.icon ?? 'tag');
  const adding = parent ? `Add to ${parent.name}` : 'Add a category';
  let subtitle = parent ? 'Create a new subcategory' : 'Create a new category';
  if (category) subtitle = 'Change its name or icon';
  return (
    <EditDialog
      icon={icon}
      subtitle={subtitle}
      title={category ? `Rename ${category.name}` : adding}
      onCancel={onCancel}
      onSave={() =>
        onSave(category ? { name, icon } : { name, icon, type, parent_id: parent?.id ?? null })
      }
    >
      <Field label="Name" value={name} onChange={setName} maxLength={60} required />
      {!category && !parent && (
        <SelectField
          label="Category type"
          value={type}
          onChange={setType}
          options={CATEGORY_TYPES}
        />
      )}
      <IconPicker value={icon} onChange={setIcon} />
    </EditDialog>
  );
}
