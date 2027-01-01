import Icon from '../../shared/components/Icon/Icon.jsx';
import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';

/** A plus button that opens a searchable list of the widgets that can be added. */
export default function AddWidget({ options, onAdd }) {
  return (
    <div className="add-widget">
      <ListSelect
        label="Add widget"
        value=""
        options={options}
        placeholder={<Icon name="plus-lg" />}
        onChoose={onAdd}
        searchable
      />
    </div>
  );
}
