import { useState } from 'react';
import { createFamily } from '../../api/families.js';
import { useAction } from '../../shared/useAction.js';
import Field from '../../shared/components/Field.jsx';
import Form from '../../shared/components/Form.jsx';
import NewPasswordFields from './NewPasswordFields.jsx';
import { checkMatch } from './passwords.js';

export default function CreateFamily({ onCreated }) {
  const [name, setName] = useState('');
  const [password, setPassword] = useState('');
  const [repeat, setRepeat] = useState('');
  const action = useAction();

  const create = async () => {
    checkMatch(password, repeat);
    const answer = await createFamily(name, password);
    onCreated({ name: answer.family.name, recoveryKey: answer.recovery_key });
  };

  return (
    <Form title="Create a family" action={action} submitLabel="Create" onSubmit={create}>
      <Field label="Family name" value={name} onChange={setName} maxLength={60} required />
      <NewPasswordFields
        password={password}
        onPassword={setPassword}
        repeat={repeat}
        onRepeat={setRepeat}
      />
    </Form>
  );
}
