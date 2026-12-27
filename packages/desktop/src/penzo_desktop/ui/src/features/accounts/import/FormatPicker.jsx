import ListSelect from '../../../shared/components/ListSelect/ListSelect.jsx';
import IconButton from './IconButton.jsx';

/** One row to pick a saved format or start a new mapping. */
export default function FormatPicker({ formats, selected, onSelect }) {
  if (!formats.length) return null;
  return (
    <div className="import-card import-formats">
      <ListSelect
        label="Saved formats"
        placeholder="New mapping"
        value={selected}
        options={formats.map((each) => ({
          value: each.id,
          label: each.name,
          icon: 'file-earmark-spreadsheet',
        }))}
        onChoose={onSelect}
      />
      <IconButton icon="plus-lg" label="New mapping" onClick={() => onSelect('')} />
    </div>
  );
}
