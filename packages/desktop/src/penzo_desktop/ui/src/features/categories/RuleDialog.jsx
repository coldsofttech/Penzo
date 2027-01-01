import { useState } from 'react';
import Field from '../../shared/components/Field/Field.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import { assignable } from '../../shared/categoryOptions.js';
import { categoryOptions } from './options.js';

/** Add a rule, or change `rule`. Every condition filled in must match. */
export default function RuleDialog({ rule, categories, accounts, onSave, onCancel }) {
  const options = categoryOptions(assignable(categories));
  const [values, setValues] = useState({
    category_id: rule?.category_id ?? options[0]?.value ?? '',
    merchant: rule?.merchant ?? '',
    text: rule?.text ?? '',
    min_amount: rule?.min_amount ?? '',
    max_amount: rule?.max_amount ?? '',
    account_id: rule?.account_id ?? '',
  });
  const field = (name, label, props) => (
    <Field
      label={label}
      value={values[name]}
      onChange={(value) => setValues((old) => ({ ...old, [name]: value }))}
      {...props}
    />
  );
  const select = (name, label, choices) => (
    <SelectField
      label={label}
      value={values[name]}
      onChange={(value) => setValues((old) => ({ ...old, [name]: value }))}
      options={choices}
    />
  );
  const amount = { type: 'number', min: '0', step: '0.01' };
  const save = () =>
    onSave(Object.fromEntries(Object.entries(values).map(([key, value]) => [key, value || null])));

  return (
    <EditDialog title={rule ? 'Edit rule' : 'Add a rule'} onSave={save} onCancel={onCancel}>
      {field('merchant', 'Merchant is', { maxLength: 60 })}
      {field('text', 'Description contains', { maxLength: 100 })}
      {field('min_amount', 'Amount at least', amount)}
      {field('max_amount', 'Amount at most', amount)}
      {select('account_id', 'Account', [
        { value: '', label: 'Any account' },
        ...accounts.map((each) => ({ value: each.id, label: each.name })),
      ])}
      {select('category_id', 'Set category to', options)}
    </EditDialog>
  );
}
