import { useState } from 'react';
import { changePassword } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import NewPasswordFields from '../../shared/components/NewPasswordFields/NewPasswordFields.jsx';
import { checkMatch } from '../../shared/passwords.js';
import PenzoIntro from './PenzoIntro.jsx';

/** Replace a temporary password before anything else can be done. */
export default function ChoosePassword({ onChanged, onCancel }) {
  const [current, setCurrent] = useState('');
  const [password, setPassword] = useState('');
  const [repeat, setRepeat] = useState('');
  const action = useAction();

  const change = async () => {
    checkMatch(password, repeat);
    await changePassword(current, password);
    onChanged();
  };

  return (
    <>
      <Form
        title="Choose your password"
        action={action}
        submitLabel={
          <>
            <i className="bi bi-check-lg" aria-hidden="true" />
            Save
          </>
        }
        onSubmit={change}
      >
        <p>You signed in with a temporary password. Choose one only you know.</p>
        <Field
          label="Temporary password"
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
      </Form>
      <nav aria-label="Sign-in options">
        <button type="button" onClick={onCancel}>
          <i className="bi bi-arrow-left" aria-hidden="true" />
          Back to sign in
        </button>
      </nav>
      <PenzoIntro />
    </>
  );
}
