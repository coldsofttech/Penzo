import ItemTable from './ItemTable.jsx';
import { canChange, categoryName } from './options.js';
import { ruleName, ruleSummary } from './rules.js';

/** The merchants or rules table. Not on the screen for now. */
export default function TabContent({ tab, data, admin, onTask }) {
  const { categories, merchants, rules, accounts } = data;
  const actions = (kind, name) => (item) =>
    canChange(item, admin)
      ? [
          ['Edit', 'pencil', () => onTask({ type: kind, item })],
          [
            'Remove',
            'trash',
            () => onTask({ type: 'remove', item: { ...item, kind, ...name(item) } }),
          ],
        ]
      : [];

  if (tab === 'merchants') {
    return (
      <ItemTable
        label="Merchants"
        headings={['Merchant', 'Category']}
        items={merchants}
        cells={(each) => [each.name, categoryName(categories, each.category_id)]}
        actions={actions('merchant', () => ({}))}
        empty="No merchants of your own yet. Penzo already knows many common ones."
      />
    );
  }
  return (
    <ItemTable
      label="Rules"
      headings={['Rule', 'Conditions', 'Category']}
      items={rules}
      cells={(each) => [
        ruleName(each),
        ruleSummary(each, accounts),
        categoryName(categories, each.category_id),
      ]}
      actions={actions('rule', (each) => ({ name: ruleName(each) }))}
      empty="No rules yet."
    />
  );
}
