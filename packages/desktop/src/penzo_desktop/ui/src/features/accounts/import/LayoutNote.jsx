import Icon from '../../../shared/components/Icon/Icon.jsx';

const SOURCES = {
  saved: { icon: 'bookmark-check', text: 'Columns read with your saved format' },
  detected: { icon: 'magic', text: 'Columns detected from the headings' },
  chosen: { icon: 'sliders', text: 'Columns as you chose them' },
};

/** Says where the columns came from. */
export default function LayoutNote({ staged, formats }) {
  const source = SOURCES[staged.layout];
  if (!source) return null;
  const saved = staged.layout === 'saved' && formats.find((each) => each.id === staged.format_id);
  return (
    <p className="import-layout">
      <span className="import-layout__icon">
        <Icon name={source.icon} />
      </span>
      {source.text}
      {saved && <strong className="import-layout__name">{saved.name}</strong>}
    </p>
  );
}
