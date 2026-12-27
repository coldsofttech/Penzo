import { useState } from 'react';
import Icon from '../../../shared/components/Icon/Icon.jsx';
import ListSelect from '../../../shared/components/ListSelect/ListSelect.jsx';
import IconButton from './IconButton.jsx';

const field = (name, label, icon) => ({ name, label, icon });
const NAMED = [
  field('date', 'Date', 'calendar3'),
  field('description', 'Description', 'card-text'),
];
// The two ways a file can hold amounts, each with its own columns.
const MONEY = {
  single: [field('amount', 'Amount', 'cash')],
  split: [
    field('debit', 'Money out', 'arrow-up-right'),
    field('credit', 'Money in', 'arrow-down-left'),
  ],
};
const OPTIONAL = [
  field('balance', 'Balance', 'wallet2'),
  field('transaction_id', 'Transaction ID', 'hash'),
];

/**
 * One row for each thing to read: which column of the file holds it, and a value from there.
 * Optional ones show once they have a column or are added.
 */
export default function FieldMap({ split, columns, sample = [], mapping, onChange }) {
  const [added, setAdded] = useState([]);
  const [picked, setPicked] = useState(0);
  const at = picked < sample.length ? picked : 0;
  const shown = OPTIONAL.filter((each) => mapping[each.name] || added.includes(each.name));
  const options = [
    { value: '', label: 'Choose a column' },
    ...columns.map((name) => ({ value: name, label: name })),
  ];
  const example = (column) => {
    const index = columns.indexOf(column);
    if (index < 0 || !sample.length) return '';
    return sample[at][index] || 'Empty in this row';
  };
  const row = ({ name, label, icon }, optional) => (
    <div key={name} className="import-map-row">
      <span className={`import-map-icon${mapping[name] ? ' is-set' : ''}`}>
        <Icon name={icon} />
      </span>
      <ListSelect
        label={label}
        value={mapping[name] ?? ''}
        options={options}
        onChoose={(value) => onChange({ ...mapping, [name]: value })}
      />
      <span className="import-map-sample">{example(mapping[name])}</span>
      {optional && (
        <IconButton
          icon="x-lg"
          label={`Remove ${label}`}
          className="import-map-remove"
          onClick={() => {
            setAdded(added.filter((each) => each !== name));
            onChange({ ...mapping, [name]: '' });
          }}
        />
      )}
    </div>
  );
  const hidden = OPTIONAL.filter((each) => !shown.includes(each));

  return (
    <div className="import-map">
      <div className="import-map-head">
        <h3>Needed</h3>
        {sample.length > 1 && (
          <ListSelect
            label="Sample from"
            value={at}
            options={sample.map((_, index) => ({ value: index, label: `Row ${index + 1}` }))}
            onChoose={setPicked}
          />
        )}
      </div>
      {[...NAMED, ...MONEY[split ? 'split' : 'single']].map((each) => row(each, false))}
      <h3>Optional</h3>
      {shown.map((each) => row(each, true))}
      <div className="import-map-add">
        {hidden.map((each) => (
          <button key={each.name} type="button" onClick={() => setAdded([...added, each.name])}>
            <Icon name="plus-lg" /> {each.label}
          </button>
        ))}
      </div>
    </div>
  );
}
