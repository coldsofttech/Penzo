import { useEffect, useId, useRef, useState } from 'react';
import PasswordToggle from './PasswordToggle.jsx';
import { fieldProblem } from './fieldProblem.js';

/**
 * A labelled input, with an optional hint that screen readers read with it.
 * `children` is a control drawn inside the input box, such as a calendar button.
 * A value that breaks a constraint is explained here, not in the browser's popup.
 * `error` is the app's own complaint: it stops the form being sent, and shows once the
 * field is left.
 */
export default function Field({
  label,
  hint,
  onChange,
  inputRef,
  children,
  type,
  error,
  ...props
}) {
  const id = useId();
  const [problem, setProblem] = useState('');
  const [shown, setShown] = useState(false);
  const secret = type === 'password';
  const hintId = hint ? `${id}-hint` : undefined;
  const own = useRef(null);
  const [told, setTold] = useState(false);
  const message = error === undefined ? problem : told && error;
  const problemId = message ? `${id}-problem` : undefined;

  // Left alone without `error`, so a caller can set its own validity.
  useEffect(() => {
    if (error !== undefined) own.current.setCustomValidity(error);
  }, [error]);

  const explain = (event) => {
    event.preventDefault();
    const input = event.currentTarget;
    // Cancelling the popup also cancels the focus, so take the first such field ourselves.
    if (input.form?.querySelector('input:invalid') === input) input.focus();
    setProblem(fieldProblem(input));
    setTold(true);
  };

  return (
    <div className={children || secret ? 'field has-control' : 'field'}>
      <label htmlFor={id}>{label}</label>
      <div className="field-control">
        <input
          id={id}
          type={secret && shown ? 'text' : type}
          // An empty title stops the browser showing its own message on hover.
          title=""
          ref={error === undefined ? inputRef : own}
          aria-describedby={[problemId, hintId].filter(Boolean).join(' ') || undefined}
          aria-invalid={message ? true : undefined}
          onInvalid={explain}
          onChange={(event) => {
            setProblem('');
            setTold(false);
            onChange(event.target.value);
          }}
          {...props}
          onBlur={(event) => {
            setTold(true);
            props.onBlur?.(event);
          }}
        />
        {children}
        {secret && <PasswordToggle shown={shown} onToggle={() => setShown(!shown)} />}
      </div>
      {message && (
        <span className="field-problem" id={problemId} role="alert">
          <i className="bi bi-exclamation-circle-fill" aria-hidden="true" />
          {message}
        </span>
      )}
      {hint && <small id={hintId}>{hint}</small>}
    </div>
  );
}
