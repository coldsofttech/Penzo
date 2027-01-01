/** The eye button that shows or hides what is typed in a password field. */
export default function PasswordToggle({ shown, onToggle }) {
  return (
    <button
      type="button"
      className="field-toggle"
      aria-label={shown ? 'Hide password' : 'Show password'}
      onClick={onToggle}
    >
      <i className={shown ? 'bi bi-eye-slash' : 'bi bi-eye'} aria-hidden="true" />
    </button>
  );
}
