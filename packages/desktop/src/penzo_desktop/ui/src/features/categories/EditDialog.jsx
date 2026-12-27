import Dialog from '../../shared/components/Dialog/Dialog.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import { useAction } from '../../hooks/useAction.js';

/** A popup form. It stays open, showing why, if saving fails. */
export default function EditDialog({ title, submitLabel = 'Save', onSave, onCancel, children }) {
  const action = useAction();
  return (
    <Dialog className="card confirm" label={title} onCancel={onCancel}>
      <Form
        title={title}
        action={action}
        submitLabel={submitLabel}
        onSubmit={onSave}
        onCancel={onCancel}
      >
        {children}
      </Form>
    </Dialog>
  );
}
