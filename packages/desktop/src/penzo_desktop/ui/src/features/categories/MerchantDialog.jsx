import { useState } from 'react';
import Field from '../../shared/components/Field/Field.jsx';
import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import { REGIONS } from './filters.js';
import { categoryOptions, NO_TYPE_ICON, typeOptions } from './options.js';

/** Add a merchant, or change `merchant`. A System one only changes category. */
export default function MerchantDialog({ merchant, categories, types, onSave, onCancel }) {
  const options = categoryOptions(categories);
  const [name, setName] = useState(merchant?.name ?? '');
  const [category, setCategory] = useState(merchant?.category_id ?? options[0]?.value ?? '');
  const [type, setType] = useState(merchant?.type ?? '');
  const [region, setRegion] = useState(merchant?.region ?? '');
  const system = Boolean(merchant?.system);
  const details = { name, category_id: category, type: type || null, region: region || null };
  return (
    <EditDialog
      title={merchant ? `Edit ${merchant.name}` : 'Add a merchant'}
      onCancel={onCancel}
      onSave={() => onSave(system ? { category_id: category } : details)}
    >
      {!system && <Field label="Name" value={name} onChange={setName} maxLength={60} required />}
      <SelectField label="Category" value={category} onChange={setCategory} options={options} />
      {!system && (
        <>
          <ListSelect
            label="Type"
            value={type}
            onChoose={setType}
            options={[
              { value: '', label: 'None', icon: NO_TYPE_ICON },
              ...typeOptions(types, merchant?.type),
            ]}
          />
          <SelectField
            label="Region"
            value={region}
            onChange={setRegion}
            options={[{ value: '', label: 'None' }, ...REGIONS]}
          />
        </>
      )}
    </EditDialog>
  );
}
