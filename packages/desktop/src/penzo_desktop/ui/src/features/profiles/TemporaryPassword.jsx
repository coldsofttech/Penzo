/** A generated password, shown once for the admin to pass on. */
export default function TemporaryPassword({ name, password, onDone }) {
  return (
    <section aria-label="Temporary password">
      <h2>Temporary password for {name}</h2>
      <p>
        Give this to {name}. It is shown only now, and they choose their own when they first sign
        in. If it is lost, reset it again.
      </p>
      <p>
        <code className="recovery-key">{password}</code>
      </p>
      <button type="button" onClick={onDone}>
        Done
      </button>
    </section>
  );
}
