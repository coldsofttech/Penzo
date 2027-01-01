import { useState } from 'react';
import Icon from '../Icon/Icon.jsx';

/** A value shown with a button that copies it. `noun` names it, such as "password". */
export default function CopyValue({ value, noun }) {
  // null until a copy is tried, then whether it worked.
  const [copied, setCopied] = useState(null);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(value);
      setCopied(true);
    } catch {
      setCopied(false);
    }
  };

  return (
    <>
      <p className="copy-value">
        <code className="recovery-key">{value}</code>
        <button type="button" aria-label={`Copy ${noun}`} title={`Copy ${noun}`} onClick={copy}>
          <Icon name={copied ? 'clipboard-check' : 'clipboard'} />
        </button>
      </p>
      <p role="status">
        {copied === true && 'Copied.'}
        {copied === false && `Could not copy. Select the ${noun} and copy it yourself.`}
      </p>
    </>
  );
}
