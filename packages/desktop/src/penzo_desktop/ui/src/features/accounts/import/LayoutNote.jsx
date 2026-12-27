const SOURCES = {
  profile: "Columns recognised from your bank's layout.",
  detected: 'Columns detected from the headings.',
  chosen: 'Columns as you chose them.',
};

/** Says where the columns came from and, with `onChange`, offers to change them. */
export default function LayoutNote({ staged, formats, onChange }) {
  const saved = formats.find((each) => each.id === staged.format_id);
  const source =
    staged.layout === 'saved'
      ? `Columns read with your saved format${saved ? ` “${saved.name}”` : ''}.`
      : SOURCES[staged.layout];
  if (!source) return null;
  return (
    <p className="import-layout">
      {source}{' '}
      {onChange && (
        <button type="button" onClick={onChange}>
          Change columns
        </button>
      )}
    </p>
  );
}
