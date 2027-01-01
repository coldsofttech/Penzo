import { useState } from 'react';
import Field from '../../shared/components/Field/Field.jsx';
import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import KeywordsField from './KeywordsField.jsx';
import { REGIONS } from './filters.js';
import { assignable } from '../../shared/categoryOptions.js';
import { categoryOptions, NO_TYPE_ICON, typeOptions } from './options.js';

/** Add a merchant, or change `merchant`. A System one only changes category and added keywords. */
export default function MerchantDialog(props) {
  const { merchant, categories, types, keywordsAllowed = false, onSave, onCancel } = props;
  const options = categoryOptions(assignable(categories));
  const [name, setName] = useState(merchant?.name ?? '');
  const [category, setCategory] = useState(merchant?.category_id ?? options[0]?.value ?? '');
  const [type, setType] = useState(merchant?.type ?? '');
  const [region, setRegion] = useState(merchant?.region ?? '');
  const [added, setAdded] = useState(merchant?.added_keywords ?? []);
  const system = Boolean(merchant?.system);
  // Sent only when changed, so a plan without Pro can still save the rest.
  const changed = added.join('\n') !== (merchant?.added_keywords ?? []).join('\n');
  const words = changed ? { added_keywords: added } : {};
  const details = { name, category_id: category, type: type || null, region: region || null };
  return (
    <EditDialog
      title={merchant ? `Edit ${merchant.name}` : 'Add a merchant'}
      onCancel={onCancel}
      onSave={() => onSave({ ...(system ? { category_id: category } : details), ...words })}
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
      <KeywordsField
        shipped={merchant?.keywords}
        added={added}
        allowed={keywordsAllowed}
        onChange={setAdded}
      />
    </EditDialog>
  );
}
