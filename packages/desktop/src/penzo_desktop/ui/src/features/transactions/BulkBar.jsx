import { useState } from 'react';
import { assignable, categoryOptions } from '../../shared/categoryOptions.js';
import ProBadge from '../../shared/components/ProBadge/ProBadge.jsx';
import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { BULK_CATEGORY } from '../../shared/components/UpgradePrompt/messages.js';
import { merchantChoices } from './merchantChoices.js';

/** Gives every ticked transaction one category, merchant or both, which needs Pro. */
export default function BulkBar(props) {
  const { count, allowed, categories, merchants, merchantTypes, onChange } = props;
  const [category, setCategory] = useState('');
  const [merchant, setMerchant] = useState('');
  const [asked, setAsked] = useState(false);
  if (!count) return null;
  return (
    <div className="transaction-bulk">
      <span role="status">{count} selected</span>
      {allowed && (
        <>
          <ListSelect
            label="New category"
            searchable
            value={category}
            onChoose={setCategory}
            options={[
              { value: '', label: 'Keep category', icon: 'dash-circle' },
              ...categoryOptions(assignable(categories)),
            ]}
          />
          <ListSelect
            label="New merchant"
            searchable
            addable
            value={merchant}
            onChoose={(name) => setMerchant(name.slice(0, 60))}
            options={[
              { value: '', label: 'Keep merchant', icon: 'dash-circle' },
              // Without the list's own "no merchant" entry: a bulk change never removes one.
              ...merchantChoices(merchants, merchantTypes, true, merchant).slice(1),
            ]}
          />
        </>
      )}
      <button
        type="button"
        className="button-primary"
        disabled={allowed && !category && !merchant}
        onClick={() => (allowed ? onChange({ categoryId: category, merchant }) : setAsked(true))}
      >
        Apply changes {!allowed && <ProBadge />}
      </button>
      {asked && (
        <UpgradePrompt title={BULK_CATEGORY.title} onClose={() => setAsked(false)}>
          {BULK_CATEGORY.text}
        </UpgradePrompt>
      )}
    </div>
  );
}
