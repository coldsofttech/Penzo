import { shortcutProps } from '../../shortcuts/shortcuts.js';
/**
 * A titled form that shows its error and stops a second submit while busy.
 * `aside` is a control at the left end of the button row.
 * `heading` takes the place of the plain visible title.
 * `hideTitle` drops the visible heading; the title still names the form.
 * A `footer` takes the place of the submit and cancel buttons; it may be null.
 */
export default function Form({
  title,
  hideTitle,
  heading,
  action,
  submitLabel,
  onSubmit,
  onCancel,
  aside,
  footer,
  children,
}) {
  return (
    <form
      aria-label={title}
      onSubmit={(event) => {
        event.preventDefault();
        action.run(onSubmit);
      }}
    >
      {!hideTitle && (heading ?? <h2>{title}</h2>)}
      {children}
      {action.error && (
        <p className="form-error" role="alert">
          <i className="bi bi-exclamation-triangle-fill" aria-hidden="true" />
          {action.error}
        </p>
      )}
      <div className="form-actions">
        {aside}
        {footer !== undefined ? (
          footer
        ) : (
          <>
            <button type="submit" {...shortcutProps('save')} disabled={action.busy}>
              {submitLabel}
            </button>
            {onCancel && (
              <button type="button" onClick={onCancel}>
                Cancel
              </button>
            )}
          </>
        )}
      </div>
    </form>
  );
}
