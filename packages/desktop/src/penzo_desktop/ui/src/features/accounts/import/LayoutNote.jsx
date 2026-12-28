const SOURCES = {
  detected: 'Columns detected from the headings.',
  chosen: 'Columns as you chose them.',
};

/** Says where the columns came from. */
export default function LayoutNote({ staged, formats }) {
  const saved = formats.find((each) => each.id === staged.format_id);
  const source =
    staged.layout === 'saved'
      ? `Columns read with your saved format${saved ? ` “${saved.name}”` : ''}.`
      : SOURCES[staged.layout];
  return source ? <p className="import-layout">{source}</p> : null;
}
