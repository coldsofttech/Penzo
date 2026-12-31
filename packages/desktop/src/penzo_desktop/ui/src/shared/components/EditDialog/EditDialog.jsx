import Dialog from '../Dialog/Dialog.jsx';
import Form from '../Form/Form.jsx';
import Icon from '../Icon/Icon.jsx';
import { useAction } from '../../../hooks/useAction.js';
import { shortcutProps } from '../../shortcuts/shortcuts.js';

/**
 * A popup form, laid out like the confirm popups. It stays open, showing why, if saving fails.
 * `extra` is an optional `{ label, onClick }`, set apart from Cancel and Save.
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
              <button type="button" className="confirm-extra" onClick={extra.onClick}>
                {extra.label}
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
