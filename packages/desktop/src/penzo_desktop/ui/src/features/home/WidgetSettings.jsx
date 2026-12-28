import { useState } from 'react';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { SIZES } from './sizes.js';

/**
 * The popup of a list widget's settings: its size, then what `children` adds. `children` is
 * given the settings being edited and `set(name)`. Nothing changes until it is saved.
 */
export default function WidgetSettings({ name, settings, onChange, onClose, children }) {
  const [draft, setDraft] = useState(settings);
  const set = (field) => (value) => setDraft((last) => ({ ...last, [field]: value }));
  const done = (changes) => {
    onChange(changes);
    onClose();
  };
  return (
    <EditDialog
      className="widget-settings"
      icon="sliders"
      title="Widget settings"
      subtitle={name}
      extra={{ label: 'Remove widget', onClick: () => done({ hidden: true }) }}
      onCancel={onClose}
      onSave={() => done(draft)}
    >
      <SelectField label="Size" value={draft.size} options={SIZES} onChange={set('size')} />
      {children(draft, set)}
    </EditDialog>
  );
}
