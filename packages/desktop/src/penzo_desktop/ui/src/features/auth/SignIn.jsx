import { useState } from 'react';
import { unlockFamily } from '../../api/families.js';
import { useAction } from '../../shared/useAction.js';
import Field from '../../shared/components/Field.jsx';
import Form from '../../shared/components/Form.jsx';
import SelectField from '../../shared/components/SelectField.jsx';

export default function SignIn({ families, onSignedIn }) {
  const primary = families.find((family) => family.is_primary) ?? families[0];
  const [name, setName] = useState(primary.name);
  const [password, setPassword] = useState('');
  const action = useAction();

  return (
    <Form
      title="Sign in"
      action={action}
      submitLabel="Unlock"
      onSubmit={async () => onSignedIn(await unlockFamily(name, password))}
    >
      <SelectField
        label="Family"
        value={name}
        onChange={setName}
        options={families.map((family) => ({ value: family.name, label: family.name }))}
      />
      <Field
        label="Password"
        type="password"
        value={password}
        onChange={setPassword}
        autoComplete="current-password"
        required
      />
    </Form>
  );
}
