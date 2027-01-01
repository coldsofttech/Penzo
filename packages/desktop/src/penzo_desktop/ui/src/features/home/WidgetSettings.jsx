import { useState } from 'react';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';

import SizeField from './SizeField.jsx';
import { removeWidget } from './removeWidget.js';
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
      extra={removeWidget(done)}
      onCancel={onClose}
      onSave={() => done(draft)}
    >
      <SizeField value={draft.size} onChange={set('size')} />
      {children(draft, set)}
    </EditDialog>
  );
}
