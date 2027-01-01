import MultiSelect from '../MultiSelect/MultiSelect.jsx';
import { shortcutProps } from '../../shortcuts/shortcuts.js';

/** A button that opens tick boxes for which columns to show. */
export default function ColumnPicker({ columns, shown, onChange }) {
  const toggle = (column) =>
    onChange(shown.includes(column) ? shown.filter((c) => c !== column) : [...shown, column]);
  return (
    <MultiSelect
      label="Columns"
      {...shortcutProps('columns')}
      icon="layout-three-columns"
      listLabel="Columns to show"
      options={columns}
      chosen={shown}
      onToggle={toggle}
    />
  );
}
