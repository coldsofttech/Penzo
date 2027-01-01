import { useEffect, useId, useRef, useState } from 'react';
import Dialog from '../Dialog/Dialog.jsx';
import Icon from '../Icon/Icon.jsx';

/**
 * The popup that asks before something is done. `tone` is 'danger' or 'accent'. With a `phrase`,
 * the confirm button stays off until it is typed, and it is off while `blocked`. `extra` is an
 * optional `{ label, onClick }`.
 */
export default function ConfirmDialog(props) {
  const { title, subtitle, icon, tone = 'danger', phrase, extra, children } = props;
  const { confirmLabel, onConfirm, onCancel, blocked } = props;
  const [typed, setTyped] = useState('');
  const input = useRef(null);
  const id = useId();
  const ready = !blocked && (!phrase || typed.trim() === phrase.trim());

  // Runs after the dialog has opened, so it keeps the focus.
  useEffect(() => input.current?.focus(), []);

  return (
    <Dialog className="card confirm" label={title} onCancel={onCancel}>
      <form
        onSubmit={(event) => {
          event.preventDefault();
          if (ready) onConfirm();
        }}
      >
        <div className="confirm-header">
          <span className={`confirm-icon confirm-icon--${tone}`}>
            <Icon name={icon} />
          </span>
          <div>
            <h2>{title}?</h2>
            {subtitle && <p>{subtitle}</p>}
          </div>
          <button type="button" className="confirm-dismiss" aria-label="Dismiss" onClick={onCancel}>
            <Icon name="x-lg" />
          </button>
        </div>
        <div className="confirm-body">
          {children}
          {phrase && (
            <div className="confirm-phrase">
              <label htmlFor={id}>
                Type <strong>{phrase}</strong> to confirm
              </label>
              <input
                id={id}
                ref={input}
                value={typed}
                autoComplete="off"
                spellCheck={false}
                onChange={(event) => setTyped(event.target.value)}
              />
            </div>
          )}
        </div>
        <div className="confirm-footer">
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
            className={tone === 'danger' ? 'button-danger' : 'button-primary'}
            disabled={!ready}
          >
            {confirmLabel}
          </button>
        </div>
      </form>
    </Dialog>
  );
}
