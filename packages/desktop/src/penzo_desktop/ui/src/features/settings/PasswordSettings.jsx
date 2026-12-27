import { useState } from 'react';
import { changePassword } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import NewPasswordFields from '../../shared/components/NewPasswordFields/NewPasswordFields.jsx';
import { checkMatch } from '../../shared/passwords.js';
import SuccessBanner from '../../shared/components/SuccessBanner/SuccessBanner.jsx';

export default function PasswordSettings({ admin }) {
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
      {admin && <p>Your password is also the family password.</p>}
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
      <SuccessBanner message={done && 'Password changed.'} onClose={() => setDone(false)} />
    </Form>
  );
}
