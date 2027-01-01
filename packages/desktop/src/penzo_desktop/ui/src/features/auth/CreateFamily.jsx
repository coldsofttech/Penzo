import { useState } from 'react';
import { createFamily } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import NewPasswordFields from '../../shared/components/NewPasswordFields/NewPasswordFields.jsx';
import { checkMatch } from '../../shared/passwords.js';
import DateField from '../../shared/components/DateField/DateField.jsx';

export default function CreateFamily({ onCreated }) {
  const [name, setName] = useState('');
  const [adminName, setAdminName] = useState('');
  const [born, setBorn] = useState('');
  const [password, setPassword] = useState('');
  const [repeat, setRepeat] = useState('');
  const action = useAction();

  const create = async () => {
    checkMatch(password, repeat);
    const answer = await createFamily({ name, adminName, born, password });
    onCreated({ name: answer.family.name, recoveryKey: answer.recovery_key });
  };

  return (
    <Form
      title="Create a family"
      action={action}
      submitLabel={
        <>
          <i className="bi bi-house-add" aria-hidden="true" />
          Create
        </>
      }
      onSubmit={create}
    >
      <Field label="Family name" value={name} onChange={setName} maxLength={60} required />
      <Field
        label="Your name"
        hint="Your profile, the family admin. Your password is also the family password."
        value={adminName}
        onChange={setAdminName}
        maxLength={60}
        required
      />
      <DateField
        label="Your date of birth"
        hint="The admin must be 18 or over. Stored encrypted."
        value={born}
        onChange={setBorn}
        required
      />
      <NewPasswordFields
        password={password}
        onPassword={setPassword}
        repeat={repeat}
        onRepeat={setRepeat}
      />
    </Form>
  );
}
