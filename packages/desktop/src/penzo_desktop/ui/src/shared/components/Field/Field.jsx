import { useId } from 'react';

/** A labelled input, with an optional hint that screen readers read with it. */
export default function Field({ label, hint, onChange, ...props }) {
  const id = useId();
  const hintId = hint ? `${id}-hint` : undefined;
  return (
    <p className="field">
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        aria-describedby={hintId}
        onChange={(event) => onChange(event.target.value)}
        {...props}
      />
      {hint && <small id={hintId}>{hint}</small>}
    </p>
  );
}
