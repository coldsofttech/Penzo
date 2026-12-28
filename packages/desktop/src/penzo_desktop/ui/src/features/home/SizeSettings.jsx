import { useState } from 'react';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { SIZES } from './sizes.js';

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
      extra={{ label: 'Remove widget', onClick: () => done({ hidden: true }) }}
      onCancel={onClose}
      onSave={() => done({ size })}
    >
      <SelectField label="Size" value={size} options={SIZES} onChange={setSize} />
    </EditDialog>
  );
}
