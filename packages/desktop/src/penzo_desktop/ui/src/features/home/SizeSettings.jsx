import { useState } from 'react';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';

import SizeField from './SizeField.jsx';
import { removeWidget } from './removeWidget.js';
/** The settings of a widget that only has a size. Nothing changes until it is saved. */
export default function SizeSettings({ title, settings, onChange, onClose }) {
  const [size, setSize] = useState(settings.size);
  const done = (changes) => {
    onChange(changes);
    onClose();
  };
  return (
    <EditDialog
      className="widget-settings"
      icon="sliders"
      title="Widget settings"
      subtitle={title}
      extra={removeWidget(done)}
      onCancel={onClose}
      onSave={() => done({ size })}
    >
      <SizeField value={size} onChange={setSize} />
    </EditDialog>
  );
}
