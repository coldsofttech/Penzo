import { categoriesApi, merchantsApi, rulesApi } from '../../api/categories/index.js';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import CategoryDialog from './CategoryDialog.jsx';
import MergeDialog from '../../shared/components/MergeDialog/MergeDialog.jsx';
import MerchantDialog from './MerchantDialog.jsx';
import RuleDialog from './RuleDialog.jsx';
import { mergeChoices } from './mergeChoices.js';

const APIS = { category: categoriesApi, merchant: merchantsApi, rule: rulesApi };
const REMOVES = {
  category: 'Its subcategories and the rules that choose them are removed too.',
  merchant: 'Penzo stops recognising this merchant.',
  rule: 'Descriptions are no longer categorised by this rule.',
};
const SUBCATEGORY = 'The rules that choose it are removed too.';

/**
 * Whichever popup is open. `task` is `{ type, item, parent }`, where `type` is a kind to add or
 * edit, `remove` (with `item.kind`) or `merge`.
 */
export default function CategoryDialogs({ task, data, onDone, onRemove, onCancel }) {
  const { type, item, parent } = task;
  const save = (api) => (details) =>
    onDone(() => (item ? api.update(item.id, details) : api.create(details)));
  const shared = { onCancel, categories: data.categories };
  if (type === 'category') {
    return (
      <CategoryDialog category={item} parent={parent} onSave={save(categoriesApi)} {...shared} />
    );
  }
  if (type === 'merchant') {
    return (
      <MerchantDialog
        merchant={item}
        types={data.types}
        keywordsAllowed={data.merchantPlan?.keywords}
        onSave={save(merchantsApi)}
        {...shared}
      />
    );
  }
  if (type === 'rule') {
    return <RuleDialog rule={item} accounts={data.accounts} onSave={save(rulesApi)} {...shared} />;
  }
  if (type === 'merge') {
    return (
      <MergeDialog
        title={`Merge ${item.name}`}
        choices={mergeChoices(item, data)}
        onSave={(into) => onDone(() => APIS[item.kind].merge(item.id, into))}
        onCancel={onCancel}
      />
    );
  }
  return (
    <ConfirmDialog
      title={`Remove ${item.name}`}
      subtitle="This can't be undone."
      icon="trash"
      confirmLabel="Remove"
      phrase={item.kind === 'rule' ? undefined : item.name}
      onConfirm={() => onRemove(() => APIS[item.kind].remove(item.id))}
      onCancel={onCancel}
    >
      <p>{item.parent_id ? SUBCATEGORY : REMOVES[item.kind]}</p>
    </ConfirmDialog>
  );
}
