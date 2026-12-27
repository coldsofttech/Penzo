import { useState } from 'react';
import Dialog from '../../shared/components/Dialog/Dialog.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';

/** A popup with a generated password, shown once for the admin to copy and pass on. */
export default function TemporaryPassword({ name, password, onDone }) {
  // null until a copy is tried, then whether it worked.
  const [copied, setCopied] = useState(null);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(password);
      setCopied(true);
    } catch {
      setCopied(false);
    }
  };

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
        <p className="password-copy">
          <code className="recovery-key">{password}</code>
          <button type="button" aria-label="Copy password" title="Copy password" onClick={copy}>
            <Icon name={copied ? 'clipboard-check' : 'clipboard'} />
          </button>
        </p>
        <p role="status">
          {copied === true && 'Copied.'}
          {copied === false && 'Could not copy. Select the password and copy it yourself.'}
        </p>
      </div>
      <div className="confirm-footer">
        <button type="button" className="button-primary" onClick={onDone}>
          Done
        </button>
      </div>
    </Dialog>
  );
}
