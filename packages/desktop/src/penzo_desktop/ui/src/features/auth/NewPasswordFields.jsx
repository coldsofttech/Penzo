import Field from '../../shared/components/Field.jsx';

export default function NewPasswordFields({ password, onPassword, repeat, onRepeat }) {
  return (
    <>
      <Field
        label="New password"
        hint="At least 12 characters."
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
