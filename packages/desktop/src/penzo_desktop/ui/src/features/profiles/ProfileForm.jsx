import { useState } from 'react';
import { useAction } from '../../hooks/useAction.js';
import { TAX_REGIONS } from '../../shared/regions.js';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import AvatarChoice from '../../shared/components/Avatar/AvatarChoice.jsx';

const TYPES = [
  { value: 'adult', label: 'Adult (18 or over)' },
  { value: 'junior', label: 'Junior (under 18)' },
];

/**
 * Add a profile, or edit one when `profile` is given. The type of a profile cannot be edited.
 * With `own`, a member changes only their name and avatar.
 */
export default function ProfileForm({ profile, avatars, taxRegion, onSave, own }) {
  const [name, setName] = useState(profile?.name ?? '');
  const [type, setType] = useState(profile?.type ?? 'adult');
  const [born, setBorn] = useState(profile?.date_of_birth ?? '');
  const [region, setRegion] = useState(profile?.tax_region ?? taxRegion);
  const [avatar, setAvatar] = useState(profile?.avatar ?? avatars[0]);
  const action = useAction();

  const save = () => {
    if (own) return onSave({ name, avatar });
    const details = { name, avatar, tax_region: region, date_of_birth: born };
    return onSave(profile ? details : { ...details, type });
  };

  return (
    <Form
      title={profile ? `Edit ${profile.name}` : 'Add a profile'}
      action={action}
      submitLabel="Save"
      onSubmit={save}
    >
      <Field label="Name" value={name} onChange={setName} maxLength={60} required />
      {!own && (
        <>
          {!profile && <SelectField label="Type" value={type} onChange={setType} options={TYPES} />}
          <Field
            label="Date of birth"
            hint="Used to apply age rules. Stored encrypted."
            type="date"
            value={born}
            onChange={setBorn}
            required
          />
          <SelectField
            label="Tax region"
            value={region}
            onChange={setRegion}
            options={TAX_REGIONS}
          />
        </>
      )}
      <AvatarChoice avatars={avatars} value={avatar} onChange={setAvatar} />
    </Form>
  );
}
