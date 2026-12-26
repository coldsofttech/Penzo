import { useEffect, useRef, useState } from 'react';
import { loginFamily } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import Avatar from '../../shared/components/Avatar/Avatar.jsx';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';

/** The chosen profile's password. */
export default function PasswordStep({ familyName, profile, onSignedIn, onBack }) {
  const [password, setPassword] = useState('');
  const action = useAction();
  const container = useRef(null);

  // The tile that was chosen is gone, so take the keyboard to the password.
  useEffect(() => {
    container.current.querySelector('input').focus();
  }, []);

  return (
    <div className="who" ref={container}>
      <Avatar name={profile.avatar} />
      <Form
        title={`Sign in as ${profile.name}`}
        action={action}
        submitLabel={
          <>
            <i className="bi bi-unlock" aria-hidden="true" />
            Log in
          </>
        }
        onSubmit={async () => onSignedIn(await loginFamily(familyName, profile.id, password))}
      >
        <Field
          label="Password"
          type="password"
          value={password}
          onChange={setPassword}
          autoComplete="current-password"
          required
        />
      </Form>
      <button type="button" onClick={onBack}>
        <i className="bi bi-people" aria-hidden="true" />
        Switch profile
      </button>
    </div>
  );
}
