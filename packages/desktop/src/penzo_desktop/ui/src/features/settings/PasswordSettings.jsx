import { useState } from 'react';
import { changePassword } from '../../api/families.js';
import { useAction } from '../../shared/useAction.js';
import Field from '../../shared/components/Field.jsx';
import Form from '../../shared/components/Form.jsx';
import NewPasswordFields from '../auth/NewPasswordFields.jsx';
import { checkMatch } from '../auth/passwords.js';

export default function PasswordSettings() {
  const [current, setCurrent] = useState('');
  const [password, setPassword] = useState('');
  const [repeat, setRepeat] = useState('');
  const [done, setDone] = useState(false);
  const action = useAction();

  const change = async () => {
    setDone(false);
    checkMatch(password, repeat);
    await changePassword(current, password);
    setCurrent('');
    setPassword('');
    setRepeat('');
    setDone(true);
  };

  return (
    <Form title="Change password" action={action} submitLabel="Change" onSubmit={change}>
      <Field
        label="Current password"
        type="password"
        value={current}
        onChange={setCurrent}
        autoComplete="current-password"
        required
      />
      <NewPasswordFields
        password={password}
        onPassword={setPassword}
        repeat={repeat}
        onRepeat={setRepeat}
      />
      {done && <p role="status">Password changed.</p>}
    </Form>
  );
}
