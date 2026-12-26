import { useId, useState } from 'react';
import PasswordToggle from './PasswordToggle.jsx';
import { fieldProblem } from './fieldProblem.js';

/**
 * A labelled input, with an optional hint that screen readers read with it.
 * `children` is a control drawn inside the input box, such as a calendar button.
 * A value that breaks a constraint is explained here, not in the browser's popup.
 */
export default function Field({ label, hint, onChange, inputRef, children, type, ...props }) {
  const id = useId();
  const [problem, setProblem] = useState('');
  const [shown, setShown] = useState(false);
  const secret = type === 'password';
  const hintId = hint ? `${id}-hint` : undefined;
  const problemId = problem ? `${id}-problem` : undefined;

  const explain = (event) => {
    event.preventDefault();
    const input = event.currentTarget;
    // Cancelling the popup also cancels the focus, so take the first such field ourselves.
    if (input.form?.querySelector('input:invalid') === input) input.focus();
    setProblem(fieldProblem(input));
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
          ref={inputRef}
          aria-describedby={[problemId, hintId].filter(Boolean).join(' ') || undefined}
          aria-invalid={problem ? true : undefined}
          onInvalid={explain}
          onChange={(event) => {
            setProblem('');
            onChange(event.target.value);
          }}
          {...props}
        />
        {children}
        {secret && <PasswordToggle shown={shown} onToggle={() => setShown(!shown)} />}
      </div>
      {problem && (
        <span className="field-problem" id={problemId} role="alert">
          <i className="bi bi-exclamation-circle-fill" aria-hidden="true" />
          {problem}
        </span>
      )}
      {hint && <small id={hintId}>{hint}</small>}
    </div>
  );
}
