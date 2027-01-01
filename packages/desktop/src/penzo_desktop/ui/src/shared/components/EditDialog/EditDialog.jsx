import Dialog from '../Dialog/Dialog.jsx';
import Form from '../Form/Form.jsx';
import Icon from '../Icon/Icon.jsx';
import { useAction } from '../../../hooks/useAction.js';
import { shortcutProps } from '../../shortcuts/shortcuts.js';

/**
 * A popup form, laid out like the confirm popups. It stays open, showing why, if saving fails.
 * `extra` is an optional `{ label, onClick }`, set apart from Cancel and Save. With `icon` it
 * shows that instead of its label, and with `danger` it is red.
 */
export default function EditDialog(props) {
  const { title, subtitle, icon = 'pencil', submitLabel = 'Save' } = props;
  const { onSave, onCancel, children, disabled, className = '', extra } = props;
  const action = useAction();
  return (
    <Dialog
      className={`card confirm edit-dialog ${className}`.trim()}
      label={title}
      onCancel={onCancel}
    >
      <Form
        title={title}
        action={action}
        onSubmit={onSave}
        heading={
          <div className="confirm-header">
            <span className="confirm-icon confirm-icon--accent">
              <Icon name={icon} />
            </span>
            <div>
              <h2>{title}</h2>
              {subtitle && <p>{subtitle}</p>}
            </div>
            <button
              type="button"
              className="confirm-dismiss"
              aria-label="Dismiss"
              onClick={onCancel}
            >
              <Icon name="x-lg" />
            </button>
          </div>
        }
        footer={
          <>
            {extra && (
              <button
                type="button"
                className={`confirm-extra${extra.danger ? ' confirm-extra--danger' : ''}`}
                aria-label={extra.icon ? extra.label : undefined}
                title={extra.icon ? extra.label : undefined}
                onClick={extra.onClick}
              >
                {extra.icon ? <Icon name={extra.icon} /> : extra.label}
              </button>
            )}
            <button type="button" onClick={onCancel}>
              Cancel
            </button>
            <button
              type="submit"
              {...shortcutProps('save')}
              className="button-primary"
              disabled={disabled || action.busy}
            >
              {submitLabel}
            </button>
          </>
        }
      >
        <div className="confirm-body">{children}</div>
      </Form>
    </Dialog>
  );
}
