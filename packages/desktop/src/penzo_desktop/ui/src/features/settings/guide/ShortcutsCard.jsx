import CardHeading from '../../../shared/components/CardHeading/CardHeading.jsx';
import { useAddon } from '../../../shared/components/AddonSlot/useAddon.js';
import SortHeader from '../../../shared/components/SortHeader/SortHeader.jsx';
import { useSort } from '../../../hooks/useSort.js';
import { shortcuts } from '../../../shared/shortcuts/shortcuts.js';
import { sortRows } from '../../../shared/sortRows.js';

const COLUMNS = [
  ['keys', 'Shortcut'],
  ['name', 'Action'],
  ['detail', 'What it does'],
];

/** Every keyboard shortcut; a Pro one only when its add-on is installed. */
export function ShortcutsCard() {
  const addons = { remote: useAddon('remote'), 'category-rules': useAddon('category-rules') };
  // Listed as configured until a header is picked.
  const [sort, sortBy] = useSort(null);
  const rows = shortcuts
    .filter((item) => !item.pro || Reflect.get(addons, item.pro))
    .map((item) => ({
      item,
      values: { keys: item.keys.join('+'), name: item.action, detail: item.detail },
    }));
  const shown = sort.column ? sortRows(rows, sort) : rows;
  return (
    <section className="card" aria-label="Keyboard shortcuts">
      <CardHeading
        icon="keyboard"
        title="Keyboard shortcuts"
        help="Every shortcut, and what it does."
      />
      <table className="accounts-table help-table" aria-label="Keyboard shortcuts">
        <thead>
          <tr>
            {COLUMNS.map(([column, label]) => (
              <SortHeader key={column} column={column} label={label} sort={sort} onSort={sortBy} />
            ))}
          </tr>
        </thead>
        <tbody>
          {shown.map(({ item: { id, keys, either, action, detail } }) => (
            <tr key={id}>
              <th scope="row">
                {keys.map((key, index) => (
                  <span key={key}>
                    {index > 0 && (either ? ' / ' : ' + ')}
                    <kbd>{key}</kbd>
                  </span>
                ))}
              </th>
              <td>
                <strong>{action}</strong>
              </td>
              <td className="muted">{detail}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
