import CopyValue from '../../shared/components/CopyValue/CopyValue.jsx';
import Dialog from '../../shared/components/Dialog/Dialog.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';

/** A popup with a generated password, shown once for the admin to copy and pass on. */
export default function TemporaryPassword({ name, password, onDone }) {
  return (
    <Dialog className="card confirm" label="Temporary password" onCancel={onDone}>
      <div className="confirm-header">
        <span className="confirm-icon confirm-icon--accent">
          <Icon name="key" />
        </span>
        <div>
          <h2>Temporary password for {name}</h2>
        </div>
      </div>
      <div className="confirm-body">
        <p>
          Give this to {name}. It is shown only now, and they choose their own when they first sign
          in. If it is lost, reset it again.
        </p>
        <CopyValue value={password} noun="password" />
      </div>
      <div className="confirm-footer">
        <button type="button" className="button-primary" onClick={onDone}>
          Done
        </button>
      </div>
    </Dialog>
  );
}
