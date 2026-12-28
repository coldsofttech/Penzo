import { useState } from 'react';
import { categoryOptions } from '../../shared/categoryOptions.js';
import ProBadge from '../../shared/components/ProBadge/ProBadge.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { BULK_CATEGORY } from '../../shared/components/UpgradePrompt/messages.js';

/** Puts every ticked transaction in one category, which needs Pro. */
export default function BulkBar({ count, allowed, categories, onChange }) {
  const [category, setCategory] = useState('');
  const [asked, setAsked] = useState(false);
  if (!count) return null;
  return (
    <div className="transaction-bulk">
      <span role="status">{count} selected</span>
      {allowed && (
        <SelectField
          label="New category"
          value={category}
          onChange={setCategory}
          options={[{ value: '', label: 'Choose a category' }, ...categoryOptions(categories)]}
        />
      )}
      <button
        type="button"
        className="button-primary"
        disabled={allowed && !category}
        onClick={() => (allowed ? onChange(category) : setAsked(true))}
      >
        Change category {!allowed && <ProBadge />}
      </button>
      {asked && (
        <UpgradePrompt title={BULK_CATEGORY.title} onClose={() => setAsked(false)}>
          {BULK_CATEGORY.text}
        </UpgradePrompt>
      )}
    </div>
  );
}
