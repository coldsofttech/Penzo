import { useState } from 'react';
import Icon from '../Icon/Icon.jsx';

/**
 * The app's file box: click it, or drop a file on it. `label` names it, `fileName` is what has
 * been chosen and `hint` says what is accepted. `onFile` gets the file, or with `multiple` the
 * list of them.
 */
export default function FilePicker({ label, hint, accept, fileName, multiple, onFile }) {
  const [over, setOver] = useState(false);
  const take = (files) => {
    if (files[0]) onFile(multiple ? [...files] : files[0]);
  };
  return (
    // Dropping is extra: the input inside does the same by click and keyboard.
    <label
      className={`file-picker${over ? ' is-over' : ''}${fileName ? ' is-chosen' : ''}`}
      onDragOver={(event) => {
        event.preventDefault();
        setOver(true);
      }}
      onDragLeave={() => setOver(false)}
      onDrop={(event) => {
        event.preventDefault();
        setOver(false);
        take(event.dataTransfer.files);
      }}
    >
      <input
        type="file"
        aria-label={label}
        accept={accept}
        multiple={multiple}
        onChange={(event) => {
          take([...event.target.files]);
          // So that choosing the same file again is noticed.
          event.target.value = '';
        }}
      />
      <span className="file-picker-icon">
        <Icon name={fileName ? 'file-earmark-check' : 'cloud-arrow-up'} />
      </span>
      <span className="file-picker-text">
        <strong>{fileName || label}</strong>
        <small>{fileName ? 'Choose or drop another file to replace it' : hint}</small>
      </span>
      <span className="file-picker-button" aria-hidden="true">
        {fileName ? 'Change' : 'Browse'}
      </span>
    </label>
  );
}
