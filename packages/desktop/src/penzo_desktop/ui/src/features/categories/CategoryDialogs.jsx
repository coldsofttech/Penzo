import { categoriesApi, merchantsApi, rulesApi } from '../../api/categories/index.js';
import CategoryDialog from './CategoryDialog.jsx';
import MergeDialog from '../../shared/components/MergeDialog/MergeDialog.jsx';
import MerchantDialog from './MerchantDialog.jsx';
import RemoveDialog from './RemoveDialog.jsx';
import RuleDialog from './RuleDialog.jsx';
import { mergeChoices } from './mergeChoices.js';

const APIS = { category: categoriesApi, merchant: merchantsApi, rule: rulesApi };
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
    <RemoveDialog
      item={item}
      categories={data.categories}
      onConfirm={(into) => onRemove(() => APIS[item.kind].remove(item.id, into))}
      onCancel={onCancel}
    />
  );
}
