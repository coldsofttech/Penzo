import ItemTable from './ItemTable.jsx';
import { canChange, categoryName } from './options.js';
import { ruleName, ruleSummary } from './rules.js';

/** The rules table. Rules are not on the screen for now. */
export default function TabContent({ data, admin, onTask }) {
  const { categories, rules, accounts } = data;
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
