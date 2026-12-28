/** Ticks or unticks every row given; partly ticked when only some are. */
export default function SelectAll({ rows, onChange }) {
  const ticked = rows.filter((row) => row.include).length;
  return (
    <input
      type="checkbox"
      aria-label="Save all listed rows"
      checked={rows.length > 0 && ticked === rows.length}
      disabled={rows.length === 0}
      ref={(box) => {
        if (box) box.indeterminate = ticked > 0 && ticked < rows.length;
      }}
      onChange={(event) => onChange(event.target.checked)}
    />
  );
}
