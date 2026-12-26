import { useState } from 'react';
import { useAction } from '../../hooks/useAction.js';
import { countryOptions } from '../../shared/countries.js';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { INSTITUTION_KINDS } from './types.js';

/** Add an institution, or edit one when `institution` is given. */
export default function InstitutionForm({ institution, countries, onSave }) {
  const [name, setName] = useState(institution?.name ?? '');
  const [kind, setKind] = useState(institution?.kind ?? INSTITUTION_KINDS[0].value);
  const [country, setCountry] = useState(institution?.country ?? '');
  const action = useAction();

  return (
    <Form
      title={institution ? `Edit ${institution.name}` : 'Add a bank or company'}
      action={action}
      submitLabel="Save"
      onSubmit={() => onSave({ name, kind, country: country || null })}
    >
      <Field label="Name" value={name} onChange={setName} maxLength={60} required />
      <SelectField label="Kind" value={kind} onChange={setKind} options={INSTITUTION_KINDS} />
      <SelectField
        label="Country"
        value={country}
        onChange={setCountry}
        options={[{ value: '', label: 'Not set' }, ...countryOptions(countries)]}
      />
    </Form>
  );
}
