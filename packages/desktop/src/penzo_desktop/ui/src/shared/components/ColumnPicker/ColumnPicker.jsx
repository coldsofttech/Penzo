import MultiSelect from '../MultiSelect/MultiSelect.jsx';

/** A button that opens tick boxes for which columns to show. */
export default function ColumnPicker({ columns, shown, onChange }) {
  const toggle = (column) =>
    onChange(shown.includes(column) ? shown.filter((c) => c !== column) : [...shown, column]);
  return (
    <MultiSelect
      label="Columns"
      icon="layout-three-columns"
      listLabel="Columns to show"
      options={columns}
      chosen={shown}
      onToggle={toggle}
    />
  );
}
