import { useState } from 'react';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { removalChoices } from './removalChoices.js';

const REMOVES = {
  category: 'Its subcategories are removed too.',
  merchant: 'Penzo stops recognising this merchant.',
  rule: 'Descriptions are no longer categorised by this rule.',
};

/** Confirms a removal. A category also asks where its transactions go. */
export default function RemoveDialog({ item, categories, onConfirm, onCancel }) {
  const [into, setInto] = useState('');
  const category = item.kind === 'category';
  const parent = category && categories.find((each) => each.id === item.parent_id);
  return (
    <ConfirmDialog
      title={`Remove ${item.name}`}
      subtitle="This can't be undone."
      icon="trash"
      confirmLabel="Remove"
      phrase={item.kind === 'rule' ? undefined : item.name}
      onConfirm={() => onConfirm(into)}
      onCancel={onCancel}
    >
      {parent ? (
        <p>Its transactions and rules move to {parent.name}.</p>
      ) : (
        <p>{REMOVES[item.kind]}</p>
      )}
      {category && !parent && (
        <>
          <SelectField
            label="Move transactions to"
            value={into}
            onChange={setInto}
            options={removalChoices(item, categories)}
          />
          <p>{into ? 'Its rules move there too.' : 'Its rules are removed.'}</p>
        </>
      )}
    </ConfirmDialog>
  );
}
