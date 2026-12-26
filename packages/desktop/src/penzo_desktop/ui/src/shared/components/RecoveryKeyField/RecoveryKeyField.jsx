import { useLayoutEffect, useRef } from 'react';
import Field from '../Field/Field.jsx';
import { PLACEHOLDER, caretAfter, mask } from './mask.js';

/** A recovery key input that adds the dashes and capitals itself. */
export default function RecoveryKeyField({ value, onChange, ...props }) {
  const input = useRef(null);
  const caret = useRef(null);

  // Reformatting would otherwise throw the caret to the end while editing in the middle.
  useLayoutEffect(() => {
    if (caret.current === null) return;
    input.current.setSelectionRange(caret.current, caret.current);
    caret.current = null;
  }, [value]);

  return (
    <Field
      {...props}
      inputRef={input}
      value={value}
      placeholder={PLACEHOLDER}
      autoComplete="off"
      spellCheck={false}
      onChange={(typed) => {
        const { selectionStart } = input.current;
        caret.current = caretAfter(typed.slice(0, selectionStart));
        onChange(mask(typed));
      }}
    />
  );
}
