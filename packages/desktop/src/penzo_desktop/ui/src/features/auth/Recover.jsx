import { useState } from 'react';
import { recoverFamily } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import NewPasswordFields from '../../shared/components/NewPasswordFields/NewPasswordFields.jsx';
import { checkMatch } from '../../shared/passwords.js';
import RecoveryKeyField from '../../shared/components/RecoveryKeyField/RecoveryKeyField.jsx';

export default function Recover({ onRecovered }) {
  const [name, setName] = useState('');
  const [key, setKey] = useState('');
  const [password, setPassword] = useState('');
  const [repeat, setRepeat] = useState('');
  const action = useAction();

  const recover = async () => {
    checkMatch(password, repeat);
    await recoverFamily(name, key, password);
    onRecovered();
  };

  return (
    <Form
      title="Reset your password"
      action={action}
      submitLabel={
        <>
          <i className="bi bi-key" aria-hidden="true" />
          Reset
        </>
      }
      onSubmit={recover}
    >
      <p>There is no email reset. You need the recovery key saved when the family was created.</p>
      <Field label="Family name" value={name} onChange={setName} required />
      <RecoveryKeyField label="Recovery key" value={key} onChange={setKey} required />
      <NewPasswordFields
        password={password}
        onPassword={setPassword}
        repeat={repeat}
        onRepeat={setRepeat}
      />
    </Form>
  );
}
