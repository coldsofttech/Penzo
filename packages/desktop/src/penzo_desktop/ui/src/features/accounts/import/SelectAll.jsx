import RowsSelectAll from '../../../shared/components/SelectAll/SelectAll.jsx';

/** Ticks or unticks every row given; partly ticked when only some are. */
export default function SelectAll({ rows, onChange }) {
  return (
    <RowsSelectAll
      label="Save all listed rows"
      total={rows.length}
      ticked={rows.filter((row) => row.include).length}
      onChange={onChange}
    />
  );
}
