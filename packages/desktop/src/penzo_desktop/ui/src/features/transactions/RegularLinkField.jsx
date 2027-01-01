import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';

/** Which regular payment a transaction belongs to; `value` is empty for none. */
export function RegularLinkField({ payments, value, onChoose }) {
  return (
    <ListSelect
      label="Regular payment"
      searchable
      value={value}
      onChoose={onChoose}
      options={[
        { value: '', label: 'None', icon: 'dash-circle' },
        ...payments.map((each) => ({ value: each.id, label: each.name, icon: 'arrow-repeat' })),
      ]}
    />
  );
}
