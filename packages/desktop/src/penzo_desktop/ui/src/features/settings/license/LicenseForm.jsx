import { useState } from 'react';
import { setLicense } from '../../../api/license/index.js';
import CardHeading from '../../../shared/components/CardHeading/CardHeading.jsx';
import FilePicker from '../../../shared/components/FilePicker/FilePicker.jsx';
import Form from '../../../shared/components/Form/Form.jsx';
import { useAction } from '../../../hooks/useAction.js';

// Licence files are a few kilobytes; the server refuses more than this too.
const MAX_FILE_SIZE = 64 * 1024;

/** Accepts a pasted licence key, or a licence file read in the page. */
export default function LicenseForm({ onInstalled }) {
  const [key, setKey] = useState('');
  const action = useAction();

  const [fileName, setFileName] = useState('');

  const choose = (file) => {
    setFileName(file.name);
    action.run(async () => {
      if (file.size > MAX_FILE_SIZE) throw new Error('That file is too large to be a license.');
      setKey((await file.text()).trim());
    });
  };

  return (
    <Form
      title="Activate a license"
      heading={
        <CardHeading icon="key" title="Activate a license" help="Paste a key or choose a file." />
      }
      action={action}
      submitLabel="Activate"
      onSubmit={async () => {
        if (!key.trim()) throw new Error('Paste a license key or choose a license file.');
        const license = await setLicense(key.trim());
        setKey('');
        setFileName('');
        onInstalled(license);
      }}
    >
      <label>
        License key
        <textarea
          rows={4}
          value={key}
          autoComplete="off"
          spellCheck={false}
          onChange={(event) => setKey(event.target.value)}
        />
      </label>
      <FilePicker
        label="Or choose a license file"
        hint="Drop it here or click to browse."
        fileName={fileName}
        onFile={choose}
      />
    </Form>
  );
}
