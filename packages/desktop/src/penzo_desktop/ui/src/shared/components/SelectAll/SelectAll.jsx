/** Ticks or unticks every row; partly ticked when only some are. */
export default function SelectAll({ label, total, ticked, onChange }) {
  return (
    <input
      type="checkbox"
      aria-label={label}
      checked={total > 0 && ticked === total}
      disabled={total === 0}
      ref={(box) => {
        if (box) box.indeterminate = ticked > 0 && ticked < total;
      }}
      onChange={(event) => onChange(event.target.checked)}
    />
  );
}
