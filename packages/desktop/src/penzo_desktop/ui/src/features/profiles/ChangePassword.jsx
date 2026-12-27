import { useState } from 'react';
import { changePassword } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import NewPasswordFields from '../../shared/components/NewPasswordFields/NewPasswordFields.jsx';
import { checkMatch } from '../../shared/passwords.js';
import SuccessBanner from '../../shared/components/SuccessBanner/SuccessBanner.jsx';

/** The signed-in person's own password. */
export default function ChangePassword({ admin }) {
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
    <Form
      title="Change password"
      heading={
        <CardHeading
          icon="key"
          title="Change password"
          help={
            admin ? 'Your password is also the family password.' : 'The password you sign in with.'
          }
        />
      }
      action={action}
      submitLabel={
        <>
          <Icon name="check-lg" /> Change
        </>
      }
      onSubmit={change}
    >
      <div className="account-builder account-builder--single">
        <div className="account-fields password-fields">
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
        </div>
      </div>
      <SuccessBanner message={done && 'Password changed.'} onClose={() => setDone(false)} />
    </Form>
  );
}
