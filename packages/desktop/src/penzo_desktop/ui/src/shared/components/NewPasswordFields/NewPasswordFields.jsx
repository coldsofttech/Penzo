import Field from '../Field/Field.jsx';

export default function NewPasswordFields({ password, onPassword, repeat, onRepeat }) {
  return (
    <>
      <Field
        label="New password"
        hint="12 to 60 characters."
        type="password"
        value={password}
        onChange={onPassword}
        autoComplete="new-password"
        minLength={12}
        required
      />
      <Field
        label="Repeat the new password"
        type="password"
        value={repeat}
        onChange={onRepeat}
        autoComplete="new-password"
        required
      />
    </>
  );
}
