import { useState } from 'react';
import { appInfo } from '../../api/core/index.js';
import { useAction } from '../../hooks/useAction.js';

export default function AboutSettings() {
  const [about, setAbout] = useState('');
  const { run, error } = useAction();

  return (
    <section aria-label="About">
      <button
        type="button"
        onClick={() =>
          run(async () => {
            const info = await appInfo();
            setAbout(`${info.name} ${info.version}`);
          })
        }
      >
        About this app
      </button>
      {about && <p role="status">{about}</p>}
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
