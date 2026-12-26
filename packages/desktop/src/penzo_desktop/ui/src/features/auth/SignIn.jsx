import { useState } from 'react';
import { loginFamily } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import ProfilePicker from './ProfilePicker.jsx';
import { useSignInProfiles } from './useSignInProfiles.js';

export default function SignIn({ families, onSignedIn }) {
  const primary = families.find((family) => family.is_primary) ?? families[0];
  const [familyId, setFamilyId] = useState(primary.id);
  const [password, setPassword] = useState('');
  const { profiles, selected, setSelected, error } = useSignInProfiles(familyId);
  const action = useAction();
  const family = families.find((one) => one.id === familyId);

  const choose = (id) => {
    setSelected(id);
    setPassword('');
  };

  return (
    <Form
      title="Sign in"
      action={action}
      submitLabel="Log in"
      onSubmit={async () => {
        if (!selected) throw new Error('Choose your profile.');
        onSignedIn(await loginFamily(family.name, selected, password));
      }}
    >
      <SelectField
        label="Family"
        value={familyId}
        onChange={(id) => {
          setFamilyId(id);
          setPassword('');
        }}
        options={families.map((one) => ({ value: one.id, label: one.name }))}
      />
      {error && <p role="alert">{error}</p>}
      <ProfilePicker profiles={profiles} selected={selected} onChoose={choose} />
      {selected && (
        <Field
          label="Password"
          type="password"
          value={password}
          onChange={setPassword}
          autoComplete="current-password"
          required
        />
      )}
    </Form>
  );
}
