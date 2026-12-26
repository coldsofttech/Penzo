/** A titled form that shows its error and stops a second submit while busy. */
export default function Form({ title, action, submitLabel, onSubmit, children }) {
  return (
    <form
      aria-label={title}
      onSubmit={(event) => {
        event.preventDefault();
        action.run(onSubmit);
      }}
    >
      <h2>{title}</h2>
      {children}
      {action.error && <p role="alert">{action.error}</p>}
      <button type="submit" disabled={action.busy}>
        {submitLabel}
      </button>
    </form>
  );
}
